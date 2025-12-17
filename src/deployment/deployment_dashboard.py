"""
NexusLang Phase 7: Deployment Dashboard
=======================================

Web-based deployment dashboard for managing and monitoring deployments across
multiple platforms and devices with real-time performance analytics.

Author: zeroday
Date: 2025-11-07
"""

import asyncio
import json
import logging
import os
import sys
import time
import uuid
import websockets
import threading
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from enum import Enum
import socket
import ssl
from pathlib import Path

# Web framework imports
try:
    from aiohttp import web, ClientSession
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False

# Dashboard state management
class DashboardState(Enum):
    """Dashboard state"""
    INITIALIZING = "initializing"
    ACTIVE = "active"
    PAUSED = "paused"
    SHUTTING_DOWN = "shutting_down"

@dataclass
class DeploymentMetrics:
    """Real-time deployment metrics"""
    deployment_id: str
    timestamp: datetime
    status: str
    progress_percent: float
    
    # Performance metrics
    cpu_utilization: float
    memory_usage_mb: float
    network_io_mbps: float
    disk_io_mbps: float
    
    # Deployment-specific metrics
    devices_utilization: Dict[str, float]
    acceleration_utilization: Dict[str, float]
    
    # Quality metrics
    success_rate: float
    error_rate: float
    throughput_ops_per_second: float

@dataclass
class SystemStatus:
    """Overall system status"""
    timestamp: datetime
    total_deployments: int
    active_deployments: int
    successful_deployments: int
    failed_deployments: int
    system_health: str  # healthy, warning, critical
    device_status: Dict[str, Any]
    performance_summary: Dict[str, Any]

class DeploymentDashboard:
    """
    Web-based deployment dashboard for real-time monitoring and management.
    
    Provides comprehensive visualization of deployment status, performance
    metrics, device utilization, and optimization results.
    """
    
    def __init__(self, port: int = 8080, device_manager=None, deployment_engine=None, optimization_engine=None):
        self.port = port
        self.device_manager = device_manager
        self.deployment_engine = deployment_engine
        self.optimization_engine = optimization_engine
        
        self.logger = self._setup_logging()
        self.state = DashboardState.INITIALIZING
        
        # Dashboard data
        self.active_metrics: Dict[str, DeploymentMetrics] = {}
        self.system_status = SystemStatus(
            timestamp=datetime.now(),
            total_deployments=0,
            active_deployments=0,
            successful_deployments=0,
            failed_deployments=0,
            system_health="healthy",
            device_status={},
            performance_summary={}
        )
        
        # WebSocket connections for real-time updates
        self.websocket_connections: Set = set()
        self.dashboard_data_file = "/workspace/nexuslang/dashboard_data.json"
        
        # Dashboard configuration
        self.config = {
            "refresh_interval_seconds": 5,
            "max_history_entries": 1000,
            "enable_websocket_updates": True,
            "enable_performance_monitoring": True,
            "alert_thresholds": {
                "cpu_utilization": 80,
                "memory_usage_mb": 8192,
                "error_rate": 5.0
            }
        }
        
        # Dashboard routes and handlers
        self.routes = [
            ("GET", "/", self._handle_dashboard_home),
            ("GET", "/api/status", self._handle_api_status),
            ("GET", "/api/deployments", self._handle_api_deployments),
            ("POST", "/api/deploy", self._handle_api_deploy),
            ("GET", "/api/devices", self._handle_api_devices),
            ("GET", "/api/optimization", self._handle_api_optimization),
            ("GET", "/api/metrics", self._handle_api_metrics),
            ("WebSocket", "/ws", self._handle_websocket),
            ("GET", "/static/{path:.*}", self._handle_static_files)
        ]
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for dashboard"""
        logger = logging.getLogger("nexuslang.deployment_dashboard")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    async def start_dashboard(self):
        """Start the deployment dashboard"""
        self.logger.info("Starting NexusLang deployment dashboard...")
        self.state = DashboardState.ACTIVE
        
        if AIOHTTP_AVAILABLE:
            await self._start_aiohttp_dashboard()
        else:
            await self._start_simple_dashboard()
    
    async def _start_aiohttp_dashboard(self):
        """Start dashboard using aiohttp"""
        app = web.Application()
        
        # Add routes
        for method, path, handler in self.routes:
            if method == "GET":
                app.router.add_get(path, handler)
            elif method == "POST":
                app.router.add_post(path, handler)
            elif method == "WebSocket":
                app.router.add_websocket_route(path, handler)
        
        # Start background tasks
        asyncio.create_task(self._background_metrics_collection())
        asyncio.create_task(self._background_websocket_broadcast())
        
        # Start server
        runner = web.AppRunner(app)
        await runner.setup()
        
        site = web.TCPSite(runner, "0.0.0.0", self.port)
        await site.start()
        
        self.logger.info(f"Dashboard started on http://0.0.0.0:{self.port}")
        
        # Keep running
        try:
            while self.state == DashboardState.ACTIVE:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            self.logger.info("Dashboard shutdown requested")
        finally:
            await runner.cleanup()
    
    async def _start_simple_dashboard(self):
        """Start simple HTTP dashboard when aiohttp is not available"""
        import http.server
        import socketserver
        
        class DashboardHandler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory="/workspace/nexuslang/src/deployment/static", **kwargs)
            
            def do_GET(self):
                if self.path == "/":
                    self._send_dashboard_html()
                elif self.path == "/api/status":
                    self._send_api_response(self.server.dashboard._get_api_status())
                else:
                    super().do_GET()
            
            def do_POST(self):
                if self.path == "/api/deploy":
                    self._handle_api_deploy()
                else:
                    super().do_POST()
            
            def _send_dashboard_html(self):
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(self.server.dashboard._generate_dashboard_html().encode())
            
            def _send_api_response(self, data):
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(data).encode())
        
        # Create server
        handler = DashboardHandler
        with socketserver.TCPServer(("", self.port), handler) as httpd:
            httpd.dashboard = self  # Reference to dashboard instance
            
            self.logger.info(f"Simple dashboard started on http://0.0.0.0:{self.port}")
            
            try:
                while self.state == DashboardState.ACTIVE:
                    httpd.handle_request()
            except KeyboardInterrupt:
                self.logger.info("Dashboard shutdown requested")
    
    async def _background_metrics_collection(self):
        """Background task to collect and update metrics"""
        while self.state == DashboardState.ACTIVE:
            try:
                await self._collect_system_metrics()
                await self._collect_deployment_metrics()
                await self._update_system_status()
                await self._save_dashboard_data()
                
                await asyncio.sleep(self.config["refresh_interval_seconds"])
                
            except Exception as e:
                self.logger.error(f"Error in metrics collection: {e}")
                await asyncio.sleep(5)
    
    async def _collect_system_metrics(self):
        """Collect system-level metrics"""
        try:
            import psutil
            
            # System metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Update system status
            self.system_status.timestamp = datetime.now()
            self.system_status.performance_summary = {
                "cpu_utilization": cpu_percent,
                "memory_utilization": memory.percent,
                "disk_utilization": disk.percent,
                "memory_available_gb": memory.available / (1024**3),
                "disk_free_gb": disk.free / (1024**3)
            }
            
        except Exception as e:
            self.logger.error(f"Error collecting system metrics: {e}")
    
    async def _collect_deployment_metrics(self):
        """Collect deployment-specific metrics"""
        try:
            # Simulate deployment metrics collection
            for deployment_id in list(self.active_metrics.keys()):
                metrics = self.active_metrics[deployment_id]
                
                # Simulate progress updates
                if metrics.progress_percent < 100:
                    metrics.progress_percent += 5
                    if metrics.progress_percent > 100:
                        metrics.progress_percent = 100
                
                # Update timestamp
                metrics.timestamp = datetime.now()
            
            # Remove completed deployments
            completed_deployments = [
                deployment_id for deployment_id, metrics in self.active_metrics.items()
                if metrics.progress_percent >= 100
            ]
            
            for deployment_id in completed_deployments:
                del self.active_metrics[deployment_id]
                
        except Exception as e:
            self.logger.error(f"Error collecting deployment metrics: {e}")
    
    async def _update_system_status(self):
        """Update overall system status"""
        try:
            # Update deployment counts
            self.system_status.active_deployments = len(self.active_metrics)
            
            # Calculate system health
            health_score = 100
            perf_summary = self.system_status.performance_summary
            
            if perf_summary.get("cpu_utilization", 0) > 90:
                health_score -= 20
            elif perf_summary.get("cpu_utilization", 0) > 80:
                health_score -= 10
            
            if perf_summary.get("memory_utilization", 0) > 90:
                health_score -= 20
            elif perf_summary.get("memory_utilization", 0) > 80:
                health_score -= 10
            
            if perf_summary.get("disk_utilization", 0) > 90:
                health_score -= 20
            
            if health_score >= 90:
                self.system_status.system_health = "healthy"
            elif health_score >= 70:
                self.system_status.system_health = "warning"
            else:
                self.system_status.system_health = "critical"
                
        except Exception as e:
            self.logger.error(f"Error updating system status: {e}")
    
    async def _save_dashboard_data(self):
        """Save dashboard data to file"""
        try:
            data = {
                "system_status": asdict(self.system_status),
                "active_metrics": {k: asdict(v) for k, v in self.active_metrics.items()},
                "last_update": datetime.now().isoformat()
            }
            
            with open(self.dashboard_data_file, 'w') as f:
                json.dump(data, f, indent=2, default=str)
                
        except Exception as e:
            self.logger.error(f"Error saving dashboard data: {e}")
    
    async def _background_websocket_broadcast(self):
        """Background task to broadcast updates via WebSocket"""
        while self.state == DashboardState.ACTIVE:
            try:
                if self.websocket_connections:
                    update_data = {
                        "type": "dashboard_update",
                        "timestamp": datetime.now().isoformat(),
                        "system_status": asdict(self.system_status),
                        "active_deployments": len(self.active_metrics),
                        "metrics": {k: asdict(v) for k, v in self.active_metrics.items()}
                    }
                    
                    # Broadcast to all connected clients
                    disconnected = set()
                    for websocket in self.websocket_connections:
                        try:
                            await websocket.send(json.dumps(update_data))
                        except websockets.exceptions.ConnectionClosed:
                            disconnected.add(websocket)
                    
                    # Remove disconnected clients
                    self.websocket_connections -= disconnected
                
                await asyncio.sleep(2)  # Broadcast every 2 seconds
                
            except Exception as e:
                self.logger.error(f"Error in WebSocket broadcast: {e}")
                await asyncio.sleep(5)
    
    async def _handle_dashboard_home(self, request):
        """Handle dashboard home page request"""
        html = self._generate_dashboard_html()
        return web.Response(text=html, content_type="text/html")
    
    async def _handle_api_status(self, request):
        """Handle API status request"""
        data = self._get_api_status()
        return web.json_response(data)
    
    async def _handle_api_deployments(self, request):
        """Handle deployments API request"""
        data = {
            "active_deployments": len(self.active_metrics),
            "deployments": [asdict(metrics) for metrics in self.active_metrics.values()],
            "total_deployments": self.system_status.total_deployments,
            "success_rate": self.system_status.successful_deployments / max(1, self.system_status.total_deployments)
        }
        return web.json_response(data)
    
    async def _handle_api_deploy(self, request):
        """Handle deployment API request"""
        try:
            data = await request.json()
            
            # Simulate deployment creation
            deployment_id = str(uuid.uuid4())
            metrics = DeploymentMetrics(
                deployment_id=deployment_id,
                timestamp=datetime.now(),
                status="in_progress",
                progress_percent=0.0,
                cpu_utilization=0.0,
                memory_usage_mb=0.0,
                network_io_mbps=0.0,
                disk_io_mbps=0.0,
                devices_utilization={},
                acceleration_utilization={},
                success_rate=100.0,
                error_rate=0.0,
                throughput_ops_per_second=0.0
            )
            
            self.active_metrics[deployment_id] = metrics
            self.system_status.total_deployments += 1
            
            return web.json_response({
                "success": True,
                "deployment_id": deployment_id,
                "status": "created"
            })
            
        except Exception as e:
            return web.json_response({
                "success": False,
                "error": str(e)
            })
    
    async def _handle_api_devices(self, request):
        """Handle devices API request"""
        if self.device_manager:
            devices = await self.device_manager.detect_all_devices()
            device_data = {k: asdict(v) for k, v in devices.items()}
        else:
            device_data = {}
        
        return web.json_response({"devices": device_data})
    
    async def _handle_api_optimization(self, request):
        """Handle optimization API request"""
        if self.optimization_engine:
            stats = self.optimization_engine.get_optimization_statistics()
        else:
            stats = {}
        
        return web.json_response({"optimization_stats": stats})
    
    async def _handle_api_metrics(self, request):
        """Handle metrics API request"""
        data = {
            "system_status": asdict(self.system_status),
            "active_metrics": {k: asdict(v) for k, v in self.active_metrics.items()},
            "timestamp": datetime.now().isoformat()
        }
        return web.json_response(data)
    
    async def _handle_websocket(self, request):
        """Handle WebSocket connections"""
        websocket, path = await request.ws()
        self.websocket_connections.add(websocket)
        
        try:
            async for message in websocket:
                # Handle incoming WebSocket messages
                if message.type == web.WSMsgType.TEXT:
                    data = json.loads(message.data)
                    if data.get("type") == "ping":
                        await websocket.send(json.dumps({"type": "pong"}))
                        
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            self.websocket_connections.discard(websocket)
    
    async def _handle_static_files(self, request):
        """Handle static file requests"""
        path = request.match_info.get('path')
        return web.Response(text="Static file placeholder", content_type="text/plain")
    
    def _get_api_status(self) -> Dict[str, Any]:
        """Get API status response data"""
        return {
            "status": "running",
            "timestamp": datetime.now().isoformat(),
            "system_health": self.system_status.system_health,
            "active_deployments": self.system_status.active_deployments,
            "total_deployments": self.system_status.total_deployments,
            "version": "1.0.0"
        }
    
    def _generate_dashboard_html(self) -> str:
        """Generate HTML for the dashboard"""
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NexusLang Deployment Dashboard</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #1a1a1a;
            color: #ffffff;
            line-height: 1.6;
        }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 1rem 2rem;
            box-shadow: 0 2px 10px rgba(0,0,0,0.3);
        }}
        
        .header h1 {{
            font-size: 2rem;
            font-weight: 300;
        }}
        
        .dashboard-container {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            grid-template-rows: auto auto 1fr;
            gap: 2rem;
            padding: 2rem;
            max-width: 1400px;
            margin: 0 auto;
        }}
        
        .status-card {{
            background: #2d2d2d;
            border-radius: 10px;
            padding: 1.5rem;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        }}
        
        .status-card h2 {{
            color: #667eea;
            margin-bottom: 1rem;
            font-size: 1.3rem;
        }}
        
        .metric {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 0.8rem;
            padding: 0.5rem 0;
            border-bottom: 1px solid #404040;
        }}
        
        .metric:last-child {{
            border-bottom: none;
        }}
        
        .metric-value {{
            font-weight: bold;
            color: #4CAF50;
        }}
        
        .deployments-list {{
            grid-column: 1 / -1;
            background: #2d2d2d;
            border-radius: 10px;
            padding: 1.5rem;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
        }}
        
        .deployment-item {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1rem;
            margin: 0.5rem 0;
            background: #404040;
            border-radius: 5px;
            border-left: 4px solid #667eea;
        }}
        
        .progress-bar {{
            width: 200px;
            height: 8px;
            background: #555;
            border-radius: 4px;
            overflow: hidden;
            margin: 0.5rem 0;
        }}
        
        .progress-fill {{
            height: 100%;
            background: linear-gradient(90deg, #4CAF50, #8BC34A);
            transition: width 0.3s ease;
        }}
        
        .status-indicator {{
            padding: 0.3rem 0.8rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: bold;
            text-transform: uppercase;
        }}
        
        .status-in-progress {{
            background: #FF9800;
            color: #000;
        }}
        
        .status-completed {{
            background: #4CAF50;
            color: #fff;
        }}
        
        .status-failed {{
            background: #F44336;
            color: #fff;
        }}
        
        .health-healthy {{
            color: #4CAF50;
        }}
        
        .health-warning {{
            color: #FF9800;
        }}
        
        .health-critical {{
            color: #F44336;
        }}
        
        .btn {{
            background: #667eea;
            color: white;
            border: none;
            padding: 0.8rem 1.5rem;
            border-radius: 5px;
            cursor: pointer;
            font-size: 1rem;
            transition: background 0.3s;
        }}
        
        .btn:hover {{
            background: #5a6fd8;
        }}
        
        .refresh-time {{
            position: fixed;
            bottom: 1rem;
            right: 1rem;
            background: #2d2d2d;
            padding: 0.5rem 1rem;
            border-radius: 5px;
            font-size: 0.8rem;
            opacity: 0.7;
        }}
        
        @media (max-width: 768px) {{
            .dashboard-container {{
                grid-template-columns: 1fr;
                padding: 1rem;
            }}
            
            .header {{
                padding: 1rem;
            }}
            
            .header h1 {{
                font-size: 1.5rem;
            }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🚀 NexusLang Deployment Dashboard</h1>
        <p>Unified deployment across UltraOS systems</p>
    </div>
    
    <div class="dashboard-container">
        <div class="status-card">
            <h2>📊 System Status</h2>
            <div class="metric">
                <span>System Health:</span>
                <span class="metric-value health-healthy" id="system-health">Healthy</span>
            </div>
            <div class="metric">
                <span>Total Deployments:</span>
                <span class="metric-value" id="total-deployments">0</span>
            </div>
            <div class="metric">
                <span>Active Deployments:</span>
                <span class="metric-value" id="active-deployments">0</span>
            </div>
            <div class="metric">
                <span>Success Rate:</span>
                <span class="metric-value" id="success-rate">100%</span>
            </div>
        </div>
        
        <div class="status-card">
            <h2>⚡ Performance Metrics</h2>
            <div class="metric">
                <span>CPU Utilization:</span>
                <span class="metric-value" id="cpu-utilization">0%</span>
            </div>
            <div class="metric">
                <span>Memory Usage:</span>
                <span class="metric-value" id="memory-usage">0 MB</span>
            </div>
            <div class="metric">
                <span>Available Memory:</span>
                <span class="metric-value" id="available-memory">0 GB</span>
            </div>
            <div class="metric">
                <span>Disk Usage:</span>
                <span class="metric-value" id="disk-usage">0%</span>
            </div>
        </div>
        
        <div class="deployments-list">
            <h2>🚀 Active Deployments</h2>
            <div id="deployments-container">
                <p style="text-align: center; opacity: 0.7; margin: 2rem 0;">
                    No active deployments. Deploy your first application using the deploy_everywhere() API.
                </p>
            </div>
        </div>
    </div>
    
    <div class="refresh-time" id="last-update">
        Last updated: {datetime.now().strftime('%H:%M:%S')}
    </div>
    
    <script>
        // Dashboard JavaScript
        let ws = null;
        let updateInterval = null;
        
        function initDashboard() {{
            // Try to connect WebSocket
            if (window.location.protocol === 'https:') {{
                ws = new WebSocket('wss://' + window.location.host + '/ws');
            }} else {{
                ws = new WebSocket('ws://' + window.location.host + '/ws');
            }}
            
            ws.onopen = function(event) {{
                console.log('Connected to dashboard WebSocket');
            }};
            
            ws.onmessage = function(event) {{
                const data = JSON.parse(event.data);
                updateDashboard(data);
            }};
            
            ws.onclose = function(event) {{
                console.log('WebSocket connection closed');
                // Fallback to polling
                startPolling();
            }};
            
            // Start polling fallback
            startPolling();
        }}
        
        function startPolling() {{
            updateInterval = setInterval(fetchDashboardData, 5000);
            fetchDashboardData(); // Initial fetch
        }}
        
        async function fetchDashboardData() {{
            try {{
                const response = await fetch('/api/metrics');
                const data = await response.json();
                updateDashboard({{"type": "dashboard_update", "system_status": data.system_status, "metrics": data.active_metrics}});
            }} catch (error) {{
                console.error('Error fetching dashboard data:', error);
            }}
        }}
        
        function updateDashboard(data) {{
            if (data.system_status) {{
                updateSystemStatus(data.system_status);
            }}
            
            if (data.metrics) {{
                updateDeployments(data.metrics);
            }}
            
            // Update last refresh time
            document.getElementById('last-update').textContent = 
                'Last updated: ' + new Date().toLocaleTimeString();
        }}
        
        function updateSystemStatus(status) {{
            const health = status.system_health || 'healthy';
            document.getElementById('system-health').textContent = 
                health.charAt(0).toUpperCase() + health.slice(1);
            document.getElementById('system-health').className = 
                'metric-value health-' + health;
            
            document.getElementById('total-deployments').textContent = 
                status.total_deployments || 0;
            document.getElementById('active-deployments').textContent = 
                status.active_deployments || 0;
            
            const perf = status.performance_summary || {{}};
            document.getElementById('cpu-utilization').textContent = 
                Math.round(perf.cpu_utilization || 0) + '%';
            document.getElementById('memory-usage').textContent = 
                Math.round(perf.memory_utilization || 0) + '%';
            document.getElementById('available-memory').textContent = 
                (perf.memory_available_gb || 0).toFixed(1) + ' GB';
            document.getElementById('disk-usage').textContent = 
                Math.round(perf.disk_utilization || 0) + '%';
            
            // Calculate success rate
            const successRate = status.total_deployments > 0 ? 
                (status.successful_deployments / status.total_deployments * 100) : 100;
            document.getElementById('success-rate').textContent = 
                successRate.toFixed(1) + '%';
        }}
        
        function updateDeployments(metrics) {{
            const container = document.getElementById('deployments-container');
            
            if (Object.keys(metrics).length === 0) {{
                container.innerHTML = '<p style="text-align: center; opacity: 0.7; margin: 2rem 0;">No active deployments</p>';
                return;
            }}
            
            let html = '';
            for (const [id, metric] of Object.entries(metrics)) {{
                const statusClass = 'status-' + (metric.status || 'in-progress');
                const progress = metric.progress_percent || 0;
                
                html += `
                    <div class="deployment-item">
                        <div>
                            <strong>${{id.substring(0, 8)}}</strong>
                            <div class="progress-bar">
                                <div class="progress-fill" style="width: ${{progress}}%"></div>
                            </div>
                            <small>Progress: ${{progress.toFixed(1)}}%</small>
                        </div>
                        <div>
                            <span class="status-indicator ${{statusClass}}">${{metric.status || 'in-progress'}}</span>
                            <br>
                            <small>CPU: ${{(metric.cpu_utilization || 0).toFixed(1)}}%</small>
                        </div>
                    </div>
                `;
            }}
            
            container.innerHTML = html;
        }}
        
        // Initialize dashboard when page loads
        document.addEventListener('DOMContentLoaded', initDashboard);
    </script>
</body>
</html>
        """
    
    def add_deployment_metric(self, deployment_id: str, metric: DeploymentMetrics):
        """Add a deployment metric to the dashboard"""
        self.active_metrics[deployment_id] = metric
        self.logger.info(f"Added metric for deployment: {deployment_id}")
    
    def update_deployment_status(self, deployment_id: str, status: str, progress: float):
        """Update deployment status and progress"""
        if deployment_id in self.active_metrics:
            self.active_metrics[deployment_id].status = status
            self.active_metrics[deployment_id].progress_percent = progress
            self.active_metrics[deployment_id].timestamp = datetime.now()
    
    def get_dashboard_summary(self) -> Dict[str, Any]:
        """Get dashboard summary for external access"""
        return {
            "system_status": asdict(self.system_status),
            "active_deployments": len(self.active_metrics),
            "dashboard_uptime": (datetime.now() - self.system_status.timestamp).total_seconds(),
            "last_data_update": self.system_status.timestamp.isoformat()
        }
    
    async def stop_dashboard(self):
        """Stop the dashboard"""
        self.logger.info("Stopping deployment dashboard...")
        self.state = DashboardState.SHUTTING_DOWN
        
        # Close all WebSocket connections
        for websocket in self.websocket_connections.copy():
            try:
                await websocket.close()
            except:
                pass
        self.websocket_connections.clear()
        
        self.logger.info("Dashboard stopped")

if __name__ == "__main__":
    # Quick test of dashboard
    import tempfile
    import os
    
    async def test_dashboard():
        # Create test dashboard
        dashboard = DeploymentDashboard(port=8080)
        
        # Add some test metrics
        test_metric = DeploymentMetrics(
            deployment_id="test-deployment-123",
            timestamp=datetime.now(),
            status="in_progress",
            progress_percent=45.5,
            cpu_utilization=25.3,
            memory_usage_mb=512.0,
            network_io_mbps=10.0,
            disk_io_mbps=5.0,
            devices_utilization={"gpu_0": 30.0},
            acceleration_utilization={"cuda": 25.0},
            success_rate=95.0,
            error_rate=5.0,
            throughput_ops_per_second=100.0
        )
        
        dashboard.add_deployment_metric("test-deployment-123", test_metric)
        
        print("Dashboard test created. Starting dashboard on port 8080...")
        print("Access at: http://localhost:8080")
        
        # Start dashboard (this will run indefinitely)
        await dashboard.start_dashboard()
    
    # Run test
    if sys.argv[1:] and sys.argv[1] == "test":
        try:
            asyncio.run(test_dashboard())
        except KeyboardInterrupt:
            print("\\nDashboard test stopped.")