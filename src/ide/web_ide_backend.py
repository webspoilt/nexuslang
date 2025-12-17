#!/usr/bin/env python3
"""
NexusLang Web IDE Backend Server
WebSocket-based backend for the NexusLang IDE with real-time code execution and debugging

Author: zeroday
Date: November 7, 2025
"""

import os
import sys
import json
import time
import asyncio
import websockets
import subprocess
import threading
import tempfile
import shutil
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, asdict
from enum import Enum
import logging
import signal
import psutil
from concurrent.futures import ThreadPoolExecutor


class MessageType(Enum):
    """WebSocket message types"""
    CODE_CHANGE = "code_change"
    CODE_EXECUTE = "code_execute"
    CODE_SAVE = "code_save"
    CODE_LOAD = "code_load"
    FILE_CREATE = "file_create"
    FILE_DELETE = "file_delete"
    DEBUG_STEP = "debug_step"
    DEBUG_CONTINUE = "debug_continue"
    DEBUG_BREAKPOINT = "debug_breakpoint"
    GET_COMPLETIONS = "get_completions"
    GET_SYNTAX_HIGHLIGHT = "get_syntax_highlight"
    GET_ERRORS = "get_errors"
    GET_HELP = "get_help"
    PING = "ping"
    PONG = "pong"
    EXECUTION_RESULT = "execution_result"
    ERROR = "error"
    INFO = "info"


@dataclass
class ClientSession:
    """Client session information"""
    client_id: str
    websocket: websockets.WebSocketServerProtocol
    workspace_path: str
    current_file: str
    debug_mode: bool = False
    breakpoints: Set[int] = set()
    last_activity: float = 0.0
    is_executing: bool = False


@dataclass
class ExecutionResult:
    """Code execution result"""
    success: bool
    output: str
    error: str
    execution_time: float
    return_code: int
    stdout: str
    stderr: str
    debug_info: Dict[str, Any] = None


class CodeAnalyzer:
    """Analyze NexusLang code for syntax and semantic errors"""
    
    def __init__(self):
        self.syntax_patterns = {
            'string': r'"[^"\\]*(\\.[^"\\]*)*"',
            'comment': r'//[^\n]*',
            'multiline_comment': r'/\*.*?\*/',
            'number': r'\b\d+\.?\d*\b',
            'keyword': r'\b(auto|break|case|char|const|continue|default|do|double|else|enum|extern|float|for|goto|if|int|long|register|return|short|signed|sizeof|static|struct|switch|typedef|union|unsigned|void|volatile|while|quantum|neuromorphic|hybrid|ai)\b',
            'operator': r'[+\-*/%=<>!&|^~?:]',
            'identifier': r'\b[a-zA-Z_][a-zA-Z0-9_]*\b',
            'delimiter': r'[()\[\]{}.,;:]',
            'string_delimiter': r'"',
        }
    
    def analyze_syntax(self, code: str) -> Dict[str, List[Dict[str, Any]]]:
        """Analyze code syntax and return highlighting info"""
        import re
        
        lines = code.split('\n')
        highlighted_lines = []
        
        for line_num, line in enumerate(lines):
            highlighted_line = line
            matches = []
            
            # Find syntax elements
            for pattern_name, pattern in self.syntax_patterns.items():
                for match in re.finditer(pattern, line):
                    matches.append({
                        'start': match.start(),
                        'end': match.end(),
                        'type': pattern_name,
                        'text': match.group()
                    })
            
            # Sort matches by position
            matches.sort(key=lambda x: x['start'])
            
            highlighted_lines.append({
                'line_number': line_num + 1,
                'content': line,
                'tokens': matches
            })
        
        return {'lines': highlighted_lines}
    
    def find_errors(self, code: str) -> List[Dict[str, Any]]:
        """Find syntax and logical errors in code"""
        errors = []
        lines = code.split('\n')
        
        for line_num, line in enumerate(lines):
            line_errors = []
            
            # Check for common syntax errors
            if line.count('(') != line.count(')'):
                line_errors.append({
                    'type': 'syntax',
                    'message': 'Unmatched parentheses',
                    'line': line_num + 1,
                    'column': 0
                })
            
            if line.count('[') != line.count(']'):
                line_errors.append({
                    'type': 'syntax',
                    'message': 'Unmatched brackets',
                    'line': line_num + 1,
                    'column': 0
                })
            
            if line.count('{') != line.count('}'):
                line_errors.append({
                    'type': 'syntax',
                    'message': 'Unmatched braces',
                    'line': line_num + 1,
                    'column': 0
                })
            
            # Check for incomplete statements
            stripped = line.strip()
            if (stripped and not stripped.startswith('//') and 
                not stripped.startswith('/*') and not stripped.endswith('*/') and
                not any(stripped.endswith(end) for end in [';', '{', '}', ')', ']'])):
                if any(keyword in stripped.lower() for keyword in ['print', 'var', 'let', 'function', 'quantum', 'neuro']):
                    line_errors.append({
                        'type': 'syntax',
                        'message': 'Incomplete statement',
                        'line': line_num + 1,
                        'column': 0
                    })
            
            # Add line errors to main errors list
            for error in line_errors:
                errors.append(error)
        
        return errors
    
    def get_completions(self, code: str, position: int) -> List[Dict[str, Any]]:
        """Get code completion suggestions"""
        # Get text before cursor
        before_cursor = code[:position]
        
        # Simple completion engine
        completions = []
        
        # NexusLang keywords
        nexus_keywords = [
            {'text': 'quantum_create_circuit', 'description': 'Create quantum circuit'},
            {'text': 'quantum_add_gate', 'description': 'Add quantum gate'},
            {'text': 'quantum_execute', 'description': 'Execute quantum circuit'},
            {'text': 'neuromorphic_create_network', 'description': 'Create neuromorphic network'},
            {'text': 'neuromorphic_simulate', 'description': 'Simulate neuromorphic network'},
            {'text': 'hybrid_execute', 'description': 'Execute hybrid computation'},
            {'text': 'ai_train', 'description': 'Train AI model'},
            {'text': 'ai_predict', 'description': 'Make AI prediction'},
            {'text': 'print', 'description': 'Print to console'},
            {'text': 'var', 'description': 'Declare variable'},
            {'text': 'let', 'description': 'Declare constant'},
            {'text': 'function', 'description': 'Define function'},
            {'text': 'if', 'description': 'Conditional statement'},
            {'text': 'for', 'description': 'Loop statement'},
            {'text': 'while', 'description': 'While loop'},
        ]
        
        # Add all completions for now (in real implementation, filter by context)
        for keyword in nexus_keywords:
            completions.append({
                'label': keyword['text'],
                'kind': 'keyword',
                'detail': keyword['description'],
                'insertText': keyword['text']
            })
        
        return completions


class CodeExecutor:
    """Execute NexusLang code and return results"""
    
    def __init__(self, workspace_dir: str):
        self.workspace_dir = Path(workspace_dir)
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.running_processes: Dict[str, subprocess.Popen] = {}
    
    def execute_code(self, code: str, filename: str = "temp.nexus") -> ExecutionResult:
        """Execute NexusLang code and return result"""
        start_time = time.time()
        
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.nexus', delete=False) as f:
                f.write(code)
                temp_file = f.name
            
            # Execute with NexusLang
            result = self._run_nexuslang(temp_file)
            
            # Clean up
            os.unlink(temp_file)
            
            end_time = time.time()
            result.execution_time = end_time - start_time
            
            return result
            
        except Exception as e:
            return ExecutionResult(
                success=False,
                output="",
                error=f"Execution error: {e}",
                execution_time=time.time() - start_time,
                return_code=-1,
                stdout="",
                stderr=str(e)
            )
    
    def _run_nexuslang(self, file_path: str) -> ExecutionResult:
        """Run NexusLang file"""
        try:
            # Try to import and use NexusLang compiler
            sys.path.insert(0, str(Path(__file__).parent.parent))
            from nexuslang import NexusLangCompiler
            
            compiler = NexusLangCompiler()
            result = compiler.compile_file(file_path)
            
            if result.success:
                return ExecutionResult(
                    success=True,
                    output=result.output,
                    error="",
                    execution_time=0.0,
                    return_code=0,
                    stdout=result.output,
                    stderr="",
                    debug_info=result.debug_info if hasattr(result, 'debug_info') else None
                )
            else:
                return ExecutionResult(
                    success=False,
                    output="",
                    error=result.error,
                    execution_time=0.0,
                    return_code=1,
                    stdout="",
                    stderr=result.error
                )
                
        except Exception as e:
            # Fallback: try to run as Python if NexusLang is not available
            try:
                process = subprocess.run(
                    ['python3', file_path],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                return ExecutionResult(
                    success=process.returncode == 0,
                    output=process.stdout,
                    error=process.stderr,
                    execution_time=0.0,
                    return_code=process.returncode,
                    stdout=process.stdout,
                    stderr=process.stderr
                )
            except subprocess.TimeoutExpired:
                return ExecutionResult(
                    success=False,
                    output="",
                    error="Execution timeout",
                    execution_time=0.0,
                    return_code=-1,
                    stdout="",
                    stderr="Execution timeout"
                )
            except Exception as fallback_error:
                return ExecutionResult(
                    success=False,
                    output="",
                    error=f"NexusLang execution failed: {e}\nFallback execution failed: {fallback_error}",
                    execution_time=0.0,
                    return_code=-1,
                    stdout="",
                    stderr=str(fallback_error)
                )
    
    def stop_execution(self, process_id: str):
        """Stop a running execution"""
        if process_id in self.running_processes:
            try:
                process = self.running_processes[process_id]
                if process.poll() is None:  # Process is still running
                    process.terminate()
                    process.wait(timeout=5)
            except Exception as e:
                print(f"Error stopping process {process_id}: {e}")


class WebIDEBackend:
    """Main WebIDE backend server"""
    
    def __init__(self, port: int = 8765, workspace_dir: str = None):
        self.port = port
        self.workspace_dir = workspace_dir or tempfile.mkdtemp(prefix="nexuslang_ide_")
        self.clients: Dict[str, ClientSession] = {}
        self.code_analyzer = CodeAnalyzer()
        self.code_executor = CodeExecutor(self.workspace_dir)
        self.websocket_server = None
        self.running = False
        
        # Create workspace directory
        Path(self.workspace_dir).mkdir(parents=True, exist_ok=True)
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    async def handle_client(self, websocket, path):
        """Handle new WebSocket client connection"""
        client_id = hashlib.md5(f"{time.time()}{websocket.remote_address}".encode()).hexdigest()[:8]
        session = ClientSession(
            client_id=client_id,
            websocket=websocket,
            workspace_path=self.workspace_dir,
            current_file="main.nexus",
            debug_mode=False,
            breakpoints=set(),
            last_activity=time.time()
        )
        
        self.clients[client_id] = session
        self.logger.info(f"Client {client_id} connected from {websocket.remote_address}")
        
        try:
            # Send welcome message
            await self._send_message(websocket, {
                "type": "info",
                "data": {
                    "message": "Welcome to NexusLang Web IDE!",
                    "client_id": client_id,
                    "workspace": self.workspace_dir
                }
            })
            
            # Handle messages
            async for message in websocket:
                await self._handle_message(session, message)
                
        except websockets.exceptions.ConnectionClosed:
            pass
        except Exception as e:
            self.logger.error(f"Error handling client {client_id}: {e}")
        finally:
            # Clean up
            if client_id in self.clients:
                del self.clients[client_id]
            self.logger.info(f"Client {client_id} disconnected")
    
    async def _handle_message(self, session: ClientSession, message_data: str):
        """Handle incoming message from client"""
        try:
            message = json.loads(message_data)
            msg_type = MessageType(message.get("type", ""))
            data = message.get("data", {})
            
            session.last_activity = time.time()
            
            if msg_type == MessageType.CODE_CHANGE:
                await self._handle_code_change(session, data)
            elif msg_type == MessageType.CODE_EXECUTE:
                await self._handle_code_execute(session, data)
            elif msg_type == MessageType.CODE_SAVE:
                await self._handle_code_save(session, data)
            elif msg_type == MessageType.CODE_LOAD:
                await self._handle_code_load(session, data)
            elif msg_type == MessageType.GET_COMPLETIONS:
                await self._handle_get_completions(session, data)
            elif msg_type == MessageType.GET_SYNTAX_HIGHLIGHT:
                await self._handle_get_syntax_highlight(session, data)
            elif msg_type == MessageType.GET_ERRORS:
                await self._handle_get_errors(session, data)
            elif msg_type == MessageType.DEBUG_BREAKPOINT:
                await self._handle_debug_breakpoint(session, data)
            elif msg_type == MessageType.PING:
                await self._handle_ping(session)
            else:
                await self._send_error(session, f"Unknown message type: {msg_type}")
                
        except json.JSONDecodeError:
            await self._send_error(session, "Invalid JSON message")
        except Exception as e:
            await self._send_error(session, f"Error processing message: {e}")
    
    async def _handle_code_change(self, session: ClientSession, data: Dict[str, Any]):
        """Handle code change"""
        code = data.get("code", "")
        line = data.get("line", 0)
        
        # Analyze code for errors
        errors = self.code_analyzer.find_errors(code)
        
        # Get syntax highlighting
        highlight_info = self.code_analyzer.analyze_syntax(code)
        
        # Send updates
        await self._send_message(session.websocket, {
            "type": "info",
            "data": {
                "message": f"Code analyzed for line {line}",
                "errors": errors,
                "highlight": highlight_info
            }
        })
    
    async def _handle_code_execute(self, session: ClientSession, data: Dict[str, Any]):
        """Handle code execution request"""
        if session.is_executing:
            await self._send_error(session, "Code is already executing")
            return
        
        code = data.get("code", "")
        filename = data.get("filename", "main.nexus")
        
        session.is_executing = True
        
        try:
            # Execute code
            result = self.code_executor.execute_code(code, filename)
            
            # Send result
            await self._send_message(session.websocket, {
                "type": "execution_result",
                "data": asdict(result)
            })
            
        except Exception as e:
            await self._send_error(session, f"Execution error: {e}")
        finally:
            session.is_executing = False
    
    async def _handle_code_save(self, session: ClientSession, data: Dict[str, Any]):
        """Handle code save request"""
        code = data.get("code", "")
        filename = data.get("filename", "main.nexus")
        
        file_path = Path(session.workspace_path) / filename
        
        try:
            file_path.write_text(code)
            await self._send_message(session.websocket, {
                "type": "info",
                "data": {"message": f"File {filename} saved successfully"}
            })
        except Exception as e:
            await self._send_error(session, f"Save error: {e}")
    
    async def _handle_code_load(self, session: ClientSession, data: Dict[str, Any]):
        """Handle code load request"""
        filename = data.get("filename", "main.nexus")
        file_path = Path(session.workspace_path) / filename
        
        try:
            if file_path.exists():
                code = file_path.read_text()
                await self._send_message(session.websocket, {
                    "type": "info",
                    "data": {
                        "message": f"File {filename} loaded successfully",
                        "code": code,
                        "filename": filename
                    }
                })
            else:
                # Create default file
                default_code = """# NexusLang Code
// Welcome to the NexusLang Web IDE!

print("Hello, NexusLang World!")

// Quantum example
quantum_create_circuit("demo", 2)
quantum_add_gate("demo", "H", 0)
print("Quantum circuit created!")

// Neuromorphic example
neuromorphic_create_network(10, "random")
print("Neuromorphic network created!")

// AI example
ai_train_model("simple_net", "iris_dataset")
print("AI model trained!")
"""
                file_path.write_text(default_code)
                await self._send_message(session.websocket, {
                    "type": "info",
                    "data": {
                        "message": f"New file {filename} created with default content",
                        "code": default_code,
                        "filename": filename
                    }
                })
        except Exception as e:
            await self._send_error(session, f"Load error: {e}")
    
    async def _handle_get_completions(self, session: ClientSession, data: Dict[str, Any]):
        """Handle code completion request"""
        code = data.get("code", "")
        position = data.get("position", 0)
        
        completions = self.code_analyzer.get_completions(code, position)
        
        await self._send_message(session.websocket, {
            "type": "info",
            "data": {
                "message": "Completions generated",
                "completions": completions
            }
        })
    
    async def _handle_get_syntax_highlight(self, session: ClientSession, data: Dict[str, Any]):
        """Handle syntax highlighting request"""
        code = data.get("code", "")
        highlight_info = self.code_analyzer.analyze_syntax(code)
        
        await self._send_message(session.websocket, {
            "type": "info",
            "data": {
                "message": "Syntax highlighting generated",
                "highlight": highlight_info
            }
        })
    
    async def _handle_get_errors(self, session: ClientSession, data: Dict[str, Any]):
        """Handle error analysis request"""
        code = data.get("code", "")
        errors = self.code_analyzer.find_errors(code)
        
        await self._send_message(session.websocket, {
            "type": "info",
            "data": {
                "message": "Errors analyzed",
                "errors": errors
            }
        })
    
    async def _handle_debug_breakpoint(self, session: ClientSession, data: Dict[str, Any]):
        """Handle debug breakpoint request"""
        line = data.get("line", 0)
        action = data.get("action", "toggle")  # toggle, add, remove
        
        if action == "toggle":
            if line in session.breakpoints:
                session.breakpoints.remove(line)
            else:
                session.breakpoints.add(line)
        elif action == "add":
            session.breakpoints.add(line)
        elif action == "remove":
            session.breakpoints.discard(line)
        
        await self._send_message(session.websocket, {
            "type": "info",
            "data": {
                "message": f"Breakpoints updated: {list(session.breakpoints)}",
                "breakpoints": list(session.breakpoints)
            }
        })
    
    async def _handle_ping(self, session: ClientSession):
        """Handle ping message"""
        await self._send_message(session.websocket, {
            "type": "pong",
            "data": {"timestamp": time.time()}
        })
    
    async def _send_message(self, websocket, message: Dict[str, Any]):
        """Send message to client"""
        try:
            await websocket.send(json.dumps(message))
        except Exception as e:
            self.logger.error(f"Error sending message: {e}")
    
    async def _send_error(self, session: ClientSession, error_message: str):
        """Send error message to client"""
        await self._send_message(session.websocket, {
            "type": "error",
            "data": {"message": error_message}
        })
    
    async def start_server(self):
        """Start the WebSocket server"""
        self.logger.info(f"Starting NexusLang Web IDE server on port {self.port}")
        self.logger.info(f"Workspace directory: {self.workspace_dir}")
        
        self.running = True
        
        try:
            self.websocket_server = await websockets.serve(
                self.handle_client,
                "localhost",
                self.port
            )
            
            self.logger.info("Server started successfully")
            
            # Keep server running
            await self.websocket_server.wait_closed()
            
        except Exception as e:
            self.logger.error(f"Server error: {e}")
        finally:
            self.running = False
            self.logger.info("Server stopped")
    
    def stop_server(self):
        """Stop the WebSocket server"""
        if self.websocket_server:
            self.websocket_server.close()
    
    def get_status(self) -> Dict[str, Any]:
        """Get server status"""
        return {
            "running": self.running,
            "port": self.port,
            "workspace": self.workspace_dir,
            "clients": len(self.clients),
            "client_sessions": [
                {
                    "client_id": session.client_id,
                    "current_file": session.current_file,
                    "debug_mode": session.debug_mode,
                    "breakpoints": list(session.breakpoints),
                    "last_activity": session.last_activity
                }
                for session in self.clients.values()
            ]
        }


async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="NexusLang Web IDE Backend")
    parser.add_argument("--port", type=int, default=8765, help="WebSocket port")
    parser.add_argument("--workspace", type=str, help="Workspace directory")
    parser.add_argument("--verbose", action="store_true", help="Verbose logging")
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.basicConfig(level=logging.DEBUG)
    
    server = WebIDEBackend(port=args.port, workspace_dir=args.workspace)
    
    def signal_handler(signum, frame):
        print("\n🛑 Shutting down server...")
        server.stop_server()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        await server.start_server()
    except KeyboardInterrupt:
        print("\n🛑 Server interrupted by user")
    except Exception as e:
        print(f"❌ Server error: {e}")
    finally:
        print("👋 Server shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())
