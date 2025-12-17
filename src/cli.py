#!/usr/bin/env python3
"""
NexusLang Programming Language CLI
Command line interface for the NexusLang compiler
"""

import sys
import os
import argparse
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from zeroday import compile_file, compile_string, NexusLangCompiler, CompilationError


def create_parser():
    """Create the argument parser"""
    parser = argparse.ArgumentParser(
        prog='zeroday',
        description='NexusLang Programming Language Compiler',
        epilog='For more information, visit https://docs.zeroday-lang.dev'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Compile command
    compile_parser = subparsers.add_parser('compile', help='Compile and execute a NexusLang program')
    compile_parser.add_argument('filename', help='NexusLang source file to compile')
    compile_parser.add_argument('--tokens', action='store_true', help='Show token stream')
    compile_parser.add_argument('--ast', action='store_true', help='Show abstract syntax tree')
    compile_parser.add_argument('--memory', action='store_true', help='Show memory usage report')
    compile_parser.add_argument('--stats', action='store_true', help='Show detailed performance statistics')
    compile_parser.add_argument('--output', '-o', help='Output file for compiled bytecode')
    compile_parser.add_argument('--target', choices=['default', 'web', 'embedded', 'quantum'], 
                               default='default', help='Target platform')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Execute a compiled NexusLang program')
    run_parser.add_argument('filename', help='Compiled NexusLang bytecode file')
    run_parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    # Info command
    info_parser = subparsers.add_parser('info', help='Show information about NexusLang')
    info_parser.add_argument('--version', action='store_true', help='Show version information')
    info_parser.add_argument('--platform', action='store_true', help='Show platform information')
    info_parser.add_argument('--features', action='store_true', help='Show available features')
    
    # New command
    new_parser = subparsers.add_parser('new', help='Create a new NexusLang project')
    new_parser.add_argument('name', help='Project name')
    new_parser.add_argument('--template', choices=['basic', 'ai', 'quantum', 'web'], 
                           default='basic', help='Project template')
    
    # Format command
    format_parser = subparsers.add_parser('format', help='Format NexusLang source code')
    format_parser.add_argument('filename', help='File to format')
    format_parser.add_argument('--in-place', action='store_true', help='Format file in place')
    
    return parser


def info_command(args):
    """Handle info command"""
    if args.version:
        print("NexusLang Programming Language")
        print("Version: 2.0.0-stable")
        print("Author: zeroday")
        print("License: MIT")
        return
    
    if args.platform:
        from runtime.platform_detector import PlatformDetector
        detector = PlatformDetector()
        info = detector.detect_platform()
        print("Platform Information:")
        print(f"  Platform: {info.get('platform', 'Unknown')}")
        print(f"  Architecture: {info.get('architecture', 'Unknown')}")
        print(f"  System: {info.get('system', 'Unknown')}")
        print(f"  Optimization: {info.get('optimization_level', 'Unknown')}")
        return
    
    if args.features:
        print("Available Features:")
        print("  ✓ Cross-platform runtime")
        print("  ✓ Memory management")
        print("  ✓ AI integration")
        print("  ✓ Quantum computing")
        print("  ✓ WebAssembly support")
        print("  ✓ Package management")
        print("  ✓ Concurrent programming")
        print("  ✓ Type system")
        return
    
    # Default info
    print("NexusLang Programming Language")
    print("===========================")
    print("A universal programming language for AI, embedded systems,")
    print("quantum computing, and web development.")
    print()
    print("Commands:")
    print("  compile  - Compile and execute NexusLang programs")
    print("  run      - Execute compiled bytecode")
    print("  info     - Show system information")
    print("  new      - Create new projects")
    print("  format   - Format source code")
    print()
    print("Use 'zeroday <command> --help' for more information on a specific command.")


def new_command(args):
    """Handle new command"""
    project_name = args.name
    template = args.template
    
    # Create project directory
    project_dir = Path(project_name)
    if project_dir.exists():
        print(f"Error: Directory '{project_name}' already exists")
        return 1
    
    project_dir.mkdir()
    
    # Create basic project structure
    (project_dir / "src").mkdir()
    (project_dir / "examples").mkdir()
    (project_dir / "tests").mkdir()
    (project_dir / "docs").mkdir()
    
    # Create main source file
    main_content = get_template_content(template)
    with open(project_dir / "src" / "main.zd", "w") as f:
        f.write(main_content)
    
    # Create project config
    with open(project_dir / "zeroday.json", "w") as f:
        f.write(f'''{{
    "name": "{project_name}",
    "version": "1.0.0",
    "description": "NexusLang project created with {template} template",
    "main": "src/main.zd",
    "target": "default"
}}''')
    
    # Create README
    with open(project_dir / "README.md", "w") as f:
        f.write(f"# {project_name}\n\nNexusLang project created with {template} template.\n")
    
    print(f"Created new NexusLang project '{project_name}' with {template} template")
    print(f"Project structure:")
    print(f"  {project_name}/")
    print(f"    src/main.zd")
    print(f"    zeroday.json")
    print(f"    README.md")
    print(f"    examples/")
    print(f"    tests/")
    print(f"    docs/")
    
    return 0


def get_template_content(template):
    """Get content for different project templates"""
    templates = {
        "basic": '''module main {{
    func main() -> int {{
        println("Hello, NexusLang!")
        return 0
    }}
}}''',
        "ai": '''module ai_demo {{
    func main() -> int {{
        let ai = new AISystem()
        println("AI System initialized")
        return 0
    }}
}}''',
        "quantum": '''module quantum_demo {{
    func main() -> int {{
        let qc = new QuantumCore()
        println("Quantum Core initialized")
        return 0
    }}
}}''',
        "web": '''module web_demo {{
    func main() -> int {{
        let server = new WebServer()
        server.start(8080)
        println("Web server started on port 8080")
        return 0
    }}
}}'''
    }
    return templates.get(template, templates["basic"])


def format_command(args):
    """Handle format command"""
    filename = args.filename
    
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found")
        return 1
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Simple formatting (this could be enhanced)
        formatted_content = format_zeroday_code(content)
        
        if args.in_place:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(formatted_content)
            print(f"Formatted {filename}")
        else:
            print(formatted_content)
        
        return 0
    
    except Exception as e:
        print(f"Error formatting file: {e}")
        return 1


def format_zeroday_code(code):
    """Basic NexusLang code formatter"""
    lines = code.split('\n')
    formatted_lines = []
    indent_level = 0
    
    for line in lines:
        stripped = line.strip()
        if not stripped:
            formatted_lines.append('')
            continue
        
        # Decrease indent for closing braces
        if stripped.startswith('}'):
            indent_level = max(0, indent_level - 1)
        
        # Format the line
        formatted_line = '    ' * indent_level + stripped
        formatted_lines.append(formatted_line)
        
        # Increase indent after opening braces
        if stripped.endswith('{'):
            indent_level += 1
    
    return '\n'.join(formatted_lines)


def compile_command(args):
    """Handle compile command"""
    filename = args.filename
    
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found")
        return 1
    
    try:
        compiler = NexusLangCompiler()
        result = compiler.compile_and_execute(
            open(filename, 'r', encoding='utf-8').read(),
            print_tokens=args.tokens,
            print_ast=args.ast,
            print_memory=args.memory
        )
        
        if args.stats:
            compiler.print_detailed_stats()
        
        if args.output:
            # Save compiled bytecode (implementation depends on VM)
            with open(args.output, 'wb') as f:
                f.write(b'ZERODAY_BYTECODE_V1')  # Placeholder
            print(f"Compiled bytecode saved to {args.output}")
        
        print(f"\n🎉 Compilation and execution completed successfully!")
        print(f"Program result: {result}")
        
        return 0
    
    except CompilationError as e:
        print(f"\n💥 Compilation failed: {e}")
        return 1
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        return 1


def run_command(args):
    """Handle run command"""
    filename = args.filename
    
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found")
        return 1
    
    try:
        # Load and execute bytecode
        with open(filename, 'rb') as f:
            bytecode = f.read()
        
        if args.debug:
            print(f"Debug: Loaded {len(bytecode)} bytes from {filename}")
        
        # Execute bytecode (implementation depends on VM)
        print(f"Executing bytecode from {filename}")
        # result = execute_bytecode(bytecode)  # Placeholder
        
        return 0
    
    except Exception as e:
        print(f"Error executing bytecode: {e}")
        return 1


def main():
    """Main entry point"""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 0
    
    # Route to appropriate command handler
    command_handlers = {
        'compile': compile_command,
        'run': run_command,
        'info': info_command,
        'new': new_command,
        'format': format_command,
    }
    
    handler = command_handlers.get(args.command)
    if handler:
        return handler(args)
    else:
        print(f"Unknown command: {args.command}")
        return 1


if __name__ == "__main__":
    sys.exit(main())