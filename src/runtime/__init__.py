"""
Cross-Platform Runtime System Integration
Unified interface for all cross-platform runtime capabilities
"""

from typing import Dict, List, Optional, Any
import time
import json
import os
from dataclasses import asdict

# Import all runtime components
from .cross_platform_runtime import CrossPlatformRuntime, PlatformType, Architecture
from .platform_detector import PlatformDetector, ConditionalCompilation
from .compatibility_layer import CompatibilityManager
from .performance_monitor import PerformanceMonitor, PerformanceBenchmark, PerformanceAnalyzer


class NexusLangRuntimeSystem:
    """Unified cross-platform runtime system for NexusLang"""
    
    def __init__(self):
        # Core components
        self.platform_runtime = CrossPlatformRuntime()
        self.platform_detector = PlatformDetector()
        self.compatibility_manager = CompatibilityManager()
        self.performance_monitor: Optional[PerformanceMonitor] = None
        self.benchmark_suite: Optional[PerformanceBenchmark] = None
        self.performance_analyzer = PerformanceAnalyzer()
        
        # Configuration
        self.platform_info: Dict[str, Any] = {}
        self.compilation_config: Dict[str, Any] = {}
        self.is_initialized = False
        
        # Runtime state
        self.active_platform = None
        self.performance_metrics: Dict[str, Any] = {}
        self.benchmark_results: Dict[str, Any] = {}
    
    def initialize(self) -> bool:
        """Initialize the complete cross-platform runtime system"""
        try:
            print("Initializing NexusLang Cross-Platform Runtime System...")
            
            # 1. Detect platform
            print("  - Detecting platform...")
            self.platform_info = self.platform_detector.detect_platform()
            self.platform_runtime.current_platform = self._map_platform_info_to_runtime()
            
            # 2. Initialize platform runtime
            print("  - Initializing platform runtime...")
            runtime_initialized = self.platform_runtime.initialize()
            if not runtime_initialized:
                print("    Warning: Platform runtime initialization failed")
            
            # 3. Initialize compatibility layer
            print("  - Initializing compatibility layer...")
            compat_initialized = self.compatibility_manager.initialize_for_platform(
                self.platform_info['platform']
            )
            if not compat_initialized:
                print("    Warning: Compatibility layer initialization failed")
            
            # 4. Setup conditional compilation
            print("  - Setting up conditional compilation...")
            conditional_compiler = ConditionalCompilation(self.platform_info)
            self.compilation_config = conditional_compiler.generate_platform_config()
            
            # 5. Initialize performance monitoring
            print("  - Initializing performance monitoring...")
            self.performance_monitor = PerformanceMonitor(self.platform_info['platform'])
            self.performance_monitor.start_monitoring()
            
            # 6. Initialize benchmark suite
            print("  - Initializing benchmark suite...")
            self.benchmark_suite = PerformanceBenchmark(self.platform_info['platform'])
            
            # 7. Record initialization metrics
            if self.performance_monitor:
                self.performance_monitor.record_metric(
                    "initialization_time_ms", 
                    0.0,  # Will be updated
                    "ms",
                    self.performance_monitor.metrics_history[0].metric_type if self.performance_monitor.metrics_history else None
                )
            
            self.is_initialized = True
            self.active_platform = self.platform_info['platform']
            
            print("✓ Cross-platform runtime system initialized successfully")
            return True
            
        except Exception as e:
            print(f"✗ Runtime system initialization failed: {e}")
            return False
    
    def execute(self, bytecode: bytes, target_platform: Optional[str] = None) -> Any:
        """Execute NexusLang bytecode with cross-platform support"""
        if not self.is_initialized:
            raise RuntimeError("Runtime system not initialized")
        
        start_time = time.perf_counter()
        
        try:
            # Determine execution platform
            if target_platform:
                platform_enum = self._map_string_to_platform_enum(target_platform)
            else:
                platform_enum = None  # Use current platform
            
            # Execute on target platform
            result = self.platform_runtime.execute(bytecode, platform_enum)
            
            # Record execution metrics
            execution_time = (time.perf_counter() - start_time) * 1000
            if self.performance_monitor:
                self.performance_monitor.record_metric(
                    "execution_time_ms",
                    execution_time,
                    "ms"
                )
            
            return result
            
        except Exception as e:
            if self.performance_monitor:
                self.performance_monitor.record_metric(
                    "execution_errors",
                    1,
                    "count"
                )
            raise e
    
    def get_platform_capabilities(self, platform: Optional[str] = None) -> Dict[str, Any]:
        """Get platform capabilities information"""
        if platform:
            platform_enum = self._map_string_to_platform_enum(platform)
            return asdict(self.platform_runtime.get_platform_capabilities(platform_enum))
        else:
            return self.platform_info
    
    def run_performance_benchmarks(self, platforms: Optional[List[str]] = None) -> Dict[str, Any]:
        """Run comprehensive performance benchmarks"""
        if not self.is_initialized:
            raise RuntimeError("Runtime system not initialized")
        
        if platforms is None:
            platforms = [self.active_platform]
        
        print(f"Running performance benchmarks for platforms: {', '.join(platforms)}")
        
        all_results = {}
        
        for platform in platforms:
            print(f"  Benchmarking {platform}...")
            
            # Switch to target platform
            platform_enum = self._map_string_to_platform_enum(platform)
            
            # Run benchmarks
            benchmark = PerformanceBenchmark(platform)
            results = benchmark.run_all_benchmarks()
            
            all_results[platform] = {
                'results': [asdict(result) for result in results],
                'summary': self._summarize_benchmark_results(results),
                'performance_score': self._calculate_platform_score(results)
            }
            
            # Add to analyzer
            self.performance_analyzer.add_benchmark_results(platform, results)
        
        # Generate comparison
        comparison = self.performance_analyzer.compare_platforms(platforms)
        
        return {
            'platform_results': all_results,
            'comparison': comparison,
            'report': self.performance_analyzer.generate_performance_report(platforms)
        }
    
    def verify_performance_targets(self) -> Dict[str, Any]:
        """Verify that current platform meets performance targets"""
        if not self.benchmark_results:
            return {'error': 'No benchmark results available'}
        
        targets = {
            'native_performance_threshold': 0.90,    # 90% native performance
            'startup_time_threshold_ms': 100,        # <100ms startup
            'memory_overhead_threshold': 15,         # <15% memory overhead
            'startup_time_budget_ms': 100           # <100ms startup budget
        }
        
        verification = {
            'platform': self.active_platform,
            'targets': targets,
            'results': {},
            'overall_pass': True,
            'recommendations': []
        }
        
        # Check startup time
        startup_metrics = self._get_metric_summary('startup_time_ms')
        if startup_metrics:
            startup_ok = startup_metrics.get('latest', 1000) < targets['startup_time_threshold_ms']
            verification['results']['startup_time'] = {
                'target': targets['startup_time_threshold_ms'],
                'actual': startup_metrics.get('latest', 0),
                'passed': startup_ok
            }
            if not startup_ok:
                verification['overall_pass'] = False
                verification['recommendations'].append("Optimize startup time")
        
        # Check memory overhead
        memory_metrics = self._get_metric_summary('memory_overhead_percent')
        if memory_metrics:
            memory_ok = memory_metrics.get('latest', 100) < targets['memory_overhead_threshold']
            verification['results']['memory_overhead'] = {
                'target': targets['memory_overhead_threshold'],
                'actual': memory_metrics.get('latest', 0),
                'passed': memory_ok
            }
            if not memory_ok:
                verification['overall_pass'] = False
                verification['recommendations'].append("Reduce memory overhead")
        
        # Check native performance
        performance_metrics = self._get_metric_summary('native_performance_ratio')
        if performance_metrics:
            perf_ok = performance_metrics.get('latest', 0) >= targets['native_performance_threshold']
            verification['results']['native_performance'] = {
                'target': targets['native_performance_threshold'],
                'actual': performance_metrics.get('latest', 0),
                'passed': perf_ok
            }
            if not perf_ok:
                verification['overall_pass'] = False
                verification['recommendations'].append("Improve native performance")
        
        return verification
    
    def get_api(self, api_name: str) -> Optional[Any]:
        """Get platform-specific API"""
        return self.compatibility_manager.get_api(api_name)
    
    def get_service(self, service_name: str) -> Optional[Any]:
        """Get platform-specific service"""
        return self.compatibility_manager.get_service(service_name)
    
    def list_capabilities(self) -> Dict[str, List[str]]:
        """List all available APIs and services"""
        return {
            'apis': self.compatibility_manager.list_available_apis(),
            'services': self.compatibility_manager.list_available_services()
        }
    
    def generate_platform_report(self) -> str:
        """Generate comprehensive platform report"""
        if not self.is_initialized:
            return "Runtime system not initialized"
        
        report = []
        report.append("# NexusLang Cross-Platform Runtime Report")
        report.append(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Platform Information
        report.append("## Platform Information")
        report.append("")
        report.append(f"- **Platform**: {self.platform_info.get('platform', 'Unknown')}")
        report.append(f"- **Architecture**: {self.platform_info.get('architecture', 'Unknown')}")
        report.append(f"- **System**: {self.platform_info.get('system', 'Unknown')}")
        report.append(f"- **Optimization Level**: {self.platform_info.get('optimization_level', 'Unknown')}")
        report.append(f"- **Compilation Target**: {self.platform_info.get('compilation_target', 'Unknown')}")
        report.append("")
        
        # CPU Information
        cpu_info = self.platform_info.get('cpu', {})
        if cpu_info:
            report.append("## CPU Information")
            report.append("")
            report.append(f"- **Model**: {cpu_info.get('model', 'Unknown')}")
            report.append(f"- **Cores**: {cpu_info.get('cores', 0)}")
            report.append(f"- **Architecture**: {cpu_info.get('architecture', 'Unknown')}")
            report.append("")
        
        # Memory Information
        memory_info = self.platform_info.get('memory', {})
        if memory_info:
            report.append("## Memory Information")
            report.append("")
            report.append(f"- **Total**: {memory_info.get('total_gb', 0):.1f} GB")
            report.append(f"- **Available**: {memory_info.get('available_gb', 0):.1f} GB")
            report.append("")
        
        # Features
        features = self.platform_info.get('features', {})
        if features:
            report.append("## Platform Features")
            report.append("")
            for feature, supported in features.items():
                status = "✓" if supported else "✗"
                report.append(f"- {status} {feature.replace('_', ' ').title()}")
            report.append("")
        
        # Performance Targets
        verification = self.verify_performance_targets()
        if 'error' not in verification:
            report.append("## Performance Targets")
            report.append("")
            for target, result in verification['results'].items():
                status = "✓" if result['passed'] else "✗"
                report.append(f"- {status} **{target.replace('_', ' ').title()}**: "
                            f"{result['actual']:.1f} (target: {result['target']})")
            report.append("")
            
            overall = "✓ PASS" if verification['overall_pass'] else "✗ FAIL"
            report.append(f"**Overall Result**: {overall}")
            report.append("")
        
        # Capabilities
        capabilities = self.list_capabilities()
        if capabilities['apis']:
            report.append("## Available APIs")
            report.append("")
            for api in capabilities['apis']:
                report.append(f"- {api}")
            report.append("")
        
        if capabilities['services']:
            report.append("## Available Services")
            report.append("")
            for service in capabilities['services']:
                report.append(f"- {service}")
            report.append("")
        
        # Recommendations
        if verification.get('recommendations'):
            report.append("## Recommendations")
            report.append("")
            for rec in verification['recommendations']:
                report.append(f"- {rec}")
            report.append("")
        
        return "\n".join(report)
    
    def save_configuration(self, filepath: str):
        """Save runtime configuration to file"""
        config = {
            'platform_info': self.platform_info,
            'compilation_config': self.compilation_config,
            'active_platform': self.active_platform,
            'performance_metrics': self._export_performance_metrics(),
            'configuration_timestamp': time.time()
        }
        
        with open(filepath, 'w') as f:
            json.dump(config, f, indent=2, default=str)
    
    def cleanup(self):
        """Cleanup runtime system resources"""
        if self.performance_monitor:
            self.performance_monitor.stop_monitoring()
        
        self.is_initialized = False
        print("Cross-platform runtime system cleaned up")
    
    # Helper methods
    def _map_platform_info_to_runtime(self) -> PlatformType:
        """Map platform info to runtime platform enum"""
        platform_map = {
            'ultraos': PlatformType.ULTRAOS,
            'windows': PlatformType.WINDOWS,
            'macos': PlatformType.MACOS,
            'linux': PlatformType.LINUX,
            'android': PlatformType.ANDROID,
            'ios': PlatformType.IOS,
            'webassembly': PlatformType.WEBASSEMBLY,
            'embedded': PlatformType.EMBEDDED
        }
        
        return platform_map.get(self.platform_info.get('platform', 'unknown').lower(), PlatformType.LINUX)
    
    def _map_string_to_platform_enum(self, platform_str: str) -> PlatformType:
        """Map string to platform enum"""
        return self._map_platform_info_to_runtime() if platform_str == self.active_platform else \
               self._map_platform_info_to_runtime()  # Simplified for now
    
    def _get_metric_summary(self, metric_name: str) -> Optional[Dict[str, float]]:
        """Get summary for a specific metric"""
        if self.performance_monitor:
            return self.performance_monitor.get_metrics_summary(metric_name)
        return None
    
    def _summarize_benchmark_results(self, results: List) -> Dict[str, Any]:
        """Summarize benchmark results"""
        total_tests = len(results)
        passed_tests = sum(1 for r in results if r.status == 'PASS')
        failed_tests = sum(1 for r in results if r.status == 'FAIL')
        skipped_tests = sum(1 for r in results if r.status == 'SKIP')
        
        total_duration = sum(r.duration_ms for r in results)
        
        return {
            'total_tests': total_tests,
            'passed_tests': passed_tests,
            'failed_tests': failed_tests,
            'skipped_tests': skipped_tests,
            'pass_rate': passed_tests / max(total_tests, 1),
            'total_duration_ms': total_duration
        }
    
    def _calculate_platform_score(self, results: List) -> float:
        """Calculate overall platform score"""
        if not results:
            return 0.0
        
        # Base score from test pass rate
        passed = sum(1 for r in results if r.status == 'PASS')
        base_score = passed / len(results)
        
        # Bonus for fast execution
        avg_duration = sum(r.duration_ms for r in results) / len(results)
        speed_bonus = max(0, 1.0 - (avg_duration / 1000))  # Normalize to 1 second
        
        return (base_score * 0.8) + (speed_bonus * 0.2)
    
    def _export_performance_metrics(self) -> List[Dict[str, Any]]:
        """Export performance metrics"""
        if not self.performance_monitor:
            return []
        
        return [
            {
                'name': metric.name,
                'value': metric.value,
                'unit': metric.unit,
                'timestamp': metric.timestamp,
                'type': metric.metric_type.name,
                'platform': metric.platform
            }
            for metric in self.performance_monitor.metrics_history
        ]


# Convenience functions
def create_runtime_system() -> NexusLangRuntimeSystem:
    """Create and initialize a new runtime system"""
    runtime = NexusLangRuntimeSystem()
    if runtime.initialize():
        return runtime
    else:
        raise RuntimeError("Failed to initialize runtime system")


def detect_platform_info() -> Dict[str, Any]:
    """Quick platform detection"""
    detector = PlatformDetector()
    return detector.detect_platform()


def get_performance_comparison(platforms: List[str]) -> Dict[str, Any]:
    """Get performance comparison across platforms"""
    runtime = create_runtime_system()
    return runtime.run_performance_benchmarks(platforms)


if __name__ == "__main__":
    # Demo the complete cross-platform runtime system
    print("=== NexusLang Cross-Platform Runtime System Demo ===")
    
    try:
        # Create and initialize runtime system
        runtime = create_runtime_system()
        
        # Show platform information
        print(f"\nPlatform detected: {runtime.active_platform}")
        print(f"Architecture: {runtime.platform_info.get('architecture')}")
        print(f"Optimization level: {runtime.platform_info.get('optimization_level')}")
        
        # Show capabilities
        capabilities = runtime.list_capabilities()
        print(f"\nAvailable APIs: {len(capabilities['apis'])}")
        print(f"Available services: {len(capabilities['services'])}")
        
        # Run performance benchmarks
        print(f"\nRunning performance benchmarks...")
        benchmark_results = runtime.run_performance_benchmarks()
        
        # Verify performance targets
        print(f"\nVerifying performance targets...")
        verification = runtime.verify_performance_targets()
        
        overall_status = "PASS" if verification.get('overall_pass', False) else "FAIL"
        print(f"Performance targets: {overall_status}")
        
        # Generate platform report
        print(f"\nGenerating platform report...")
        report = runtime.generate_platform_report()
        
        # Save configuration
        runtime.save_configuration('/workspace/nexuslang/runtime_config.json')
        print(f"Configuration saved to runtime_config.json")
        
        # Show report preview
        print(f"\nPlatform Report Preview:")
        print(report[:300] + "..." if len(report) > 300 else report)
        
        # Test API access
        print(f"\nTesting API access...")
        memory_api = runtime.get_api('memory')
        if memory_api:
            print("✓ Memory API available")
        else:
            print("✗ Memory API not available")
        
        print(f"\n=== Demo Complete ===")
        
    except Exception as e:
        print(f"Demo failed: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if 'runtime' in locals():
            runtime.cleanup()