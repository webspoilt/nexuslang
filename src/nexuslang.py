"""
NexusLang Compilation Pipeline
Main entry point for lexing, parsing, and executing NexusLang programs
"""

import time
import sys
from typing import Optional, Any

from src.lexical.lexer import Lexer, TokenType
from src.parsing.parser import Parser
from src.parsing.ast import Program
from src.runtime.vm import VirtualMachine, execute_program
from src.memory.memory import MemoryManager


class CompilationError(Exception):
    """Exception raised during compilation"""
    pass


class NexusLangCompiler:
    """Main NexusLang compiler and runtime"""
    
    def __init__(self):
        self.lexer: Optional[Lexer] = None
        self.parser: Optional[Parser] = None
        self.vm: Optional[VirtualMachine] = None
        self.memory_manager = MemoryManager()
        
        # Performance tracking
        self.compilation_stats = {
            'lexer_time': 0.0,
            'parser_time': 0.0,
            'execution_time': 0.0,
            'total_time': 0.0,
            'memory_peak': 0
        }
    
    def compile_and_execute(self, source: str, print_tokens: bool = False, 
                          print_ast: bool = False, print_memory: bool = False) -> Any:
        """Compile and execute NexusLang source code"""
        start_time = time.time()
        
        try:
            print("🔧 Compiling NexusLang program...")
            print("=" * 50)
            
            # Phase 1: Lexical Analysis
            print("📝 Phase 1: Lexical Analysis")
            lexer_start = time.time()
            
            self.lexer = Lexer(source)
            tokens = self.lexer.tokenize()
            
            lexer_time = (time.time() - lexer_start) * 1000
            self.compilation_stats['lexer_time'] = lexer_time
            
            print(f"   ✓ Tokenized {len(tokens)} tokens in {lexer_time:.2f}ms")
            
            if print_tokens:
                print("\n📋 Token Stream:")
                for i, token in enumerate(tokens[:20]):  # Show first 20 tokens
                    print(f"   {i+1:3d}. {token}")
                if len(tokens) > 20:
                    print(f"   ... and {len(tokens) - 20} more tokens")
            
            # Phase 2: Parsing
            print("\n🌳 Phase 2: Parsing and AST Construction")
            parser_start = time.time()
            
            self.parser = Parser(self.lexer)
            ast = self.parser.parse(source)
            
            parser_time = (time.time() - parser_start) * 1000
            self.compilation_stats['parser_time'] = parser_time
            
            print(f"   ✓ Parsed {len(ast.modules)} modules in {parser_time:.2f}ms")
            
            if print_ast:
                from src.parsing.ast import ASTPrinter
                printer = ASTPrinter()
                print("\n🌲 Abstract Syntax Tree:")
                print(printer.visit(ast))
            
            # Phase 3: Execution
            print("\n⚡ Phase 3: Execution")
            execution_start = time.time()
            
            self.vm = VirtualMachine()
            result = self.vm.execute(ast)
            
            execution_time = (time.time() - execution_start) * 1000
            self.compilation_stats['execution_time'] = execution_time
            
            print(f"   ✓ Executed successfully in {execution_time:.2f}ms")
            
            # Memory report
            if print_memory:
                print("\n💾 Memory Management Report:")
                self.memory_manager.print_memory_report()
            
            # Total time
            total_time = (time.time() - start_time) * 1000
            self.compilation_stats['total_time'] = total_time
            
            # Performance summary
            print("\n📊 Compilation Summary")
            print("=" * 50)
            print(f"Total Time:     {total_time:.2f}ms")
            print(f"Lexer:          {lexer_time:.2f}ms ({lexer_time/total_time*100:.1f}%)")
            print(f"Parser:         {parser_time:.2f}ms ({parser_time/total_time*100:.1f}%)")
            print(f"Execution:      {execution_time:.2f}ms ({execution_time/total_time*100:.1f}%)")
            print(f"Result:         {result}")
            
            # Check benchmark targets
            if total_time < 50:
                print("🏆 Benchmark: <50ms startup time ✅")
            else:
                print("⚠️  Benchmark: <50ms startup time ❌")
            
            return result
            
        except Exception as e:
            total_time = (time.time() - start_time) * 1000
            self.compilation_stats['total_time'] = total_time
            
            print(f"\n❌ Compilation failed after {total_time:.2f}ms")
            print(f"Error: {e}")
            raise CompilationError(f"Compilation failed: {e}")
    
    def get_performance_stats(self) -> dict:
        """Get detailed performance statistics"""
        return self.compilation_stats.copy()
    
    def print_detailed_stats(self) -> None:
        """Print detailed compilation statistics"""
        stats = self.compilation_stats
        
        print("\n📈 Detailed Performance Statistics")
        print("=" * 50)
        print(f"Lexer Performance:")
        print(f"  Time:          {stats['lexer_time']:.3f}ms")
        print(f"  Tokens/second: {len(self.lexer.tokens) / (stats['lexer_time'] / 1000):.0f}")
        
        print(f"\nParser Performance:")
        print(f"  Time:          {stats['parser_time']:.3f}ms")
        print(f"  Nodes/second:  {sum(len(module.statements) for module in self.parser.tokens) / (stats['parser_time'] / 1000):.0f}")
        
        print(f"\nExecution Performance:")
        print(f"  Time:          {stats['execution_time']:.3f}ms")
        if self.vm:
            print(f"  Instructions:  {self.vm.execution_stats['instructions_executed']}")
            print(f"  IPC:           {self.vm.execution_stats['instructions_executed'] / (stats['execution_time'] / 1000):.0f} instructions/sec")
        
        print(f"\nMemory Usage:")
        memory_stats = self.memory_manager.get_memory_stats()
        print(f"  Current:       {memory_stats['current_usage']:,} bytes")
        print(f"  Peak:          {memory_stats['peak_usage']:,} bytes")
        print(f"  Efficiency:    {memory_stats['allocation_efficiency']:.1f}%")


# Utility functions
def compile_file(filename: str, print_tokens: bool = False, 
                print_ast: bool = False, print_memory: bool = False) -> Any:
    """Compile and execute a NexusLang source file"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            source = f.read()
        
        compiler = NexusLangCompiler()
        return compiler.compile_and_execute(source, print_tokens, print_ast, print_memory)
    
    except FileNotFoundError:
        raise CompilationError(f"File not found: {filename}")
    except Exception as e:
        raise CompilationError(f"Failed to compile {filename}: {e}")


def compile_string(source: str, print_tokens: bool = False, 
                  print_ast: bool = False, print_memory: bool = False) -> Any:
    """Compile and execute NexusLang source string"""
    compiler = NexusLangCompiler()
    return compiler.compile_and_execute(source, print_tokens, print_ast, print_memory)


# Command line interface
def main():
    """Main entry point for NexusLang compiler"""
    if len(sys.argv) < 2:
        print("Usage: python -m nexuslang.compile <filename> [options]")
        print("\nOptions:")
        print("  --tokens    Show token stream")
        print("  --ast       Show abstract syntax tree")
        print("  --memory    Show memory report")
        print("  --stats     Show detailed performance statistics")
        print("\nExamples:")
        print("  python -m nexuslang.compile example.nx")
        print("  python -m nexuslang.compile example.nx --tokens --ast")
        return
    
    filename = sys.argv[1]
    print_tokens = '--tokens' in sys.argv
    print_ast = '--ast' in sys.argv
    print_memory = '--memory' in sys.argv
    print_stats = '--stats' in sys.argv
    
    try:
        compiler = NexusLangCompiler()
        result = compiler.compile_and_execute(
            open(filename).read(), 
            print_tokens, print_ast, print_memory
        )
        
        if print_stats:
            compiler.print_detailed_stats()
        
        print(f"\n🎉 Compilation and execution completed successfully!")
        print(f"Program result: {result}")
        
    except Exception as e:
        print(f"\n💥 Compilation failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()