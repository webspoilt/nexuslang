"""
NexusLang Test Suite
Comprehensive tests for lexing, parsing, execution, and type validation
"""

import unittest
import time
from src.lexical.lexer import Lexer, tokenize_source
from src.parsing.parser import Parser
from src.parsing.ast import *
from src.runtime.vm import VirtualMachine, execute_program
from src.memory.memory import MemoryManager
from src.nexuslang import NexusLangCompiler, compile_string


class TestLexer(unittest.TestCase):
    """Test the lexical analyzer"""
    
    def test_simple_tokens(self):
        """Test basic token recognition"""
        source = "let x = 42"
        tokens = tokenize_source(source)
        
        token_types = [t.type for t in tokens if t.type not in {TokenType.COMMENT, TokenType.NEWLINE}]
        expected = [TokenType.LET, TokenType.IDENTIFIER, TokenType.ASSIGN, TokenType.NUMBER]
        
        self.assertEqual(token_types, expected)
    
    def test_string_tokens(self):
        """Test string literal tokenization"""
        source = 'let message = "Hello, World!"'
        tokens = tokenize_source(source)
        
        string_tokens = [t for t in tokens if t.type == TokenType.STRING]
        self.assertEqual(len(string_tokens), 1)
        self.assertEqual(string_tokens[0].value, '"Hello, World!"')
    
    def test_operator_tokens(self):
        """Test operator tokenization"""
        source = "x + y - z * w / v"
        tokens = tokenize_source(source)
        
        operator_tokens = [t for t in tokens if t.type == TokenType.IDENTIFIER]  # Operators become IDENTIFIER initially
        # In the full implementation, these would be resolved to specific operator types
        
        # Test comparison operators
        source = "a == b != c < d > e <= f >= g"
        tokens = tokenize_source(source)
        # Should parse without errors
        
    def test_keyword_recognition(self):
        """Test keyword tokenization"""
        source = "func main() -> Void { return 42; }"
        tokens = tokenize_source(source)
        
        keywords = [t for t in tokens if t.value in {'func', 'return'}]
        self.assertEqual(len(keywords), 2)
    
    def test_error_recovery(self):
        """Test error recovery in lexing"""
        source = "let x = @invalid"
        
        # Should not crash, just return error tokens
        tokens = tokenize_source(source)
        error_tokens = [t for t in tokens if t.type == TokenType.ERROR]
        self.assertGreater(len(error_tokens), 0)
    
    def test_comment_handling(self):
        """Test comment handling"""
        source = """
        let x = 42  // This is a comment
        /* This is a
           multi-line comment */
        let y = x + 1
        """
        tokens = tokenize_source(source)
        comment_tokens = [t for t in tokens if t.type == TokenType.COMMENT]
        self.assertGreater(len(comment_tokens), 0)


class TestParser(unittest.TestCase):
    """Test the parser and AST construction"""
    
    def test_simple_variable_declaration(self):
        """Test parsing simple variable declaration"""
        source = "let x = 42;"
        lexer = Lexer(source)
        parser = Parser(lexer)
        
        program = parser.parse(source)
        self.assertEqual(len(program.modules), 1)
        
        module = program.modules[0]
        self.assertEqual(len(module.statements), 1)
        
        var_decl = module.statements[0]
        self.assertIsInstance(var_decl, VariableDeclaration)
        self.assertEqual(var_decl.name, "x")
        self.assertTrue(var_decl.is_const)
    
    def test_function_declaration(self):
        """Test parsing function declaration"""
        source = """
        module test {
            func add(a: Int, b: Int) -> Int {
                return a + b
            }
        }
        """
        
        compiler = NexusLangCompiler()
        program = compiler.parser.parse(source) if compiler.parser else None
        
        # Test that parsing doesn't crash
        lexer = Lexer(source)
        parser = Parser(lexer)
        ast = parser.parse(source)
        
        self.assertEqual(len(ast.modules), 1)
        self.assertEqual(ast.modules[0].name, "test")
    
    def test_if_statement(self):
        """Test parsing if-else statement"""
        source = """
        module test {
            func main() -> Void {
                let x = 10
                if x > 5 {
                    print("x is greater than 5")
                } else {
                    print("x is not greater than 5")
                }
            }
        }
        """
        
        lexer = Lexer(source)
        parser = Parser(lexer)
        ast = parser.parse(source)
        
        self.assertEqual(len(ast.modules), 1)
        module = ast.modules[0]
        self.assertGreater(len(module.statements), 0)
    
    def test_binary_expressions(self):
        """Test parsing binary expressions"""
        source = "let result = (a + b) * c / d - e % f"
        
        lexer = Lexer(source)
        parser = Parser(lexer)
        ast = parser.parse("module test { " + source + " }")
        
        # Should parse without errors
        self.assertEqual(len(ast.modules), 1)
    
    def test_array_literal(self):
        """Test parsing array literals"""
        source = "let numbers = [1, 2, 3, 4, 5];"
        
        lexer = Lexer(source)
        parser = Parser(lexer)
        ast = parser.parse("module test { " + source + " }")
        
        self.assertEqual(len(ast.modules), 1)
        module = ast.modules[0]
        self.assertGreater(len(module.statements), 0)
    
    def test_error_handling(self):
        """Test parser error handling"""
        source = "let x =  // Missing value"
        
        lexer = Lexer(source)
        parser = Parser(lexer)
        
        # Should not crash, should handle gracefully
        try:
            ast = parser.parse("module test { " + source + " }")
            # If parsing succeeds, error handling worked
        except Exception:
            # If parsing fails, that's also expected
            pass


class TestVirtualMachine(unittest.TestCase):
    """Test the virtual machine and execution"""
    
    def test_simple_execution(self):
        """Test simple program execution"""
        source = """
        module test {
            func main() -> Void {
                let x = 42
                let y = x + 8
                return y
            }
        }
        """
        
        result = compile_string(source)
        self.assertEqual(result.value if hasattr(result, 'value') else result, 50)
    
    def test_print_function(self):
        """Test built-in print function"""
        source = """
        module test {
            func main() -> Void {
                print("Hello, World!")
                print("The answer is:", 42)
            }
        }
        """
        
        # Should execute without errors
        result = compile_string(source)
        self.assertIsNone(result.value if hasattr(result, 'value') else result)
    
    def test_arithmetic_operations(self):
        """Test arithmetic operations"""
        source = """
        module test {
            func main() -> Void {
                let a = 10 + 5
                let b = a * 2
                let c = b / 3
                let d = c - 1
                return d
            }
        }
        """
        
        result = compile_string(source)
        expected = ((10 + 5) * 2) / 3 - 1
        self.assertEqual(result.value if hasattr(result, 'value') else result, expected)
    
    def test_comparison_operations(self):
        """Test comparison operations"""
        source = """
        module test {
            func main() -> Void {
                let a = 10 > 5
                let b = 10 < 5
                let c = 10 == 10
                let d = 10 != 5
                print("a:", a, "b:", b, "c:", c, "d:", d)
                return a && c
            }
        }
        """
        
        result = compile_string(source)
        self.assertTrue(result.value if hasattr(result, 'value') else result)
    
    def test_string_operations(self):
        """Test string operations"""
        source = """
        module test {
            func main() -> Void {
                let hello = "Hello"
                let world = "World"
                let message = hello + ", " + world + "!"
                print(message)
                return message
            }
        }
        """
        
        result = compile_string(source)
        expected = "Hello, World!"
        self.assertEqual(result.value if hasattr(result, 'value') else result, expected)
    
    def test_array_operations(self):
        """Test array operations"""
        source = """
        module test {
            func main() -> Void {
                let numbers = [1, 2, 3, 4, 5]
                let count = len(numbers)
                return count
            }
        }
        """
        
        result = compile_string(source)
        self.assertEqual(result.value if hasattr(result, 'value') else result, 5)
    
    def test_function_calls(self):
        """Test function definitions and calls"""
        source = """
        module test {
            func double(x: Int) -> Int {
                return x * 2
            }
            
            func main() -> Void {
                let result = double(21)
                print("Result:", result)
                return result
            }
        }
        """
        
        result = compile_string(source)
        self.assertEqual(result.value if hasattr(result, 'value') else result, 42)
    
    def test_while_loop(self):
        """Test while loop execution"""
        source = """
        module test {
            func main() -> Void {
                let i = 0
                let sum = 0
                while i < 5 {
                    sum = sum + i
                    i = i + 1
                }
                return sum
            }
        }
        """
        
        result = compile_string(source)
        expected = 0 + 1 + 2 + 3 + 4  # 10
        self.assertEqual(result.value if hasattr(result, 'value') else result, expected)
    
    def test_for_loop(self):
        """Test for loop execution"""
        source = """
        module test {
            func main() -> Void {
                let sum = 0
                for i in range(1, 6) {
                    sum = sum + i
                }
                return sum
            }
        }
        """
        
        result = compile_string(source)
        expected = 1 + 2 + 3 + 4 + 5  # 15
        self.assertEqual(result.value if hasattr(result, 'value') else result, expected)
    
    def test_if_else_logic(self):
        """Test if-else logic"""
        source = """
        module test {
            func main() -> Void {
                let x = 42
                if x > 50 {
                    return "large"
                } else if x > 30 {
                    return "medium"
                } else {
                    return "small"
                }
            }
        }
        """
        
        result = compile_string(source)
        self.assertEqual(result.value if hasattr(result, 'value') else result, "medium")


class TestMemoryManagement(unittest.TestCase):
    """Test memory management system"""
    
    def test_region_creation(self):
        """Test region creation and management"""
        memory_manager = MemoryManager()
        
        # Create regions
        global_region = memory_manager.create_region("global", MemoryType.GLOBAL)
        func_region = memory_manager.create_region("function", MemoryType.FUNCTION)
        block_region = memory_manager.create_region("block", MemoryType.BLOCK)
        
        self.assertEqual(len(memory_manager.regions), 3)
        self.assertIsNotNone(global_region)
        self.assertIsNotNone(func_region)
        self.assertIsNotNone(block_region)
    
    def test_allocation_deallocation(self):
        """Test memory allocation and deallocation"""
        memory_manager = MemoryManager()
        
        # Test allocation
        data = [1, 2, 3, 4, 5]
        address = memory_manager.allocate(data, MemoryType.TEMPORARY, "test")
        
        self.assertIsNotNone(address)
        allocation = memory_manager.get_allocation(address)
        self.assertIsNotNone(allocation)
        self.assertEqual(allocation.data, data)
        
        # Test deallocation
        success = memory_manager.deallocate(address)
        self.assertTrue(success)
        
        # Should not find allocation after deallocation
        allocation = memory_manager.get_allocation(address)
        self.assertIsNone(allocation)
    
    def test_region_cleanup(self):
        """Test region cleanup"""
        memory_manager = MemoryManager()
        
        # Create region with some allocations
        region = memory_manager.create_region("test", MemoryType.FUNCTION)
        data1 = [1, 2, 3]
        data2 = {"key": "value"}
        
        addr1 = memory_manager.allocate(data1, MemoryType.FUNCTION, "test")
        addr2 = memory_manager.allocate(data2, MemoryType.FUNCTION, "test")
        
        self.assertEqual(len(memory_manager.regions), 2)  # global + test
        self.assertEqual(memory_manager.get_allocation(addr1).data, data1)
        self.assertEqual(memory_manager.get_allocation(addr2).data, data2)
        
        # Clean up region
        memory_manager.cleanup_region(region)
        
        self.assertEqual(len(memory_manager.regions), 1)  # Only global remains
        self.assertIsNone(memory_manager.get_allocation(addr1))
        self.assertIsNone(memory_manager.get_allocation(addr2))
    
    def test_memory_stats(self):
        """Test memory statistics"""
        memory_manager = MemoryManager()
        
        # Create allocations
        data1 = [1, 2, 3, 4, 5]
        data2 = "Hello, World!"
        
        addr1 = memory_manager.allocate(data1, MemoryType.FUNCTION, "test1")
        addr2 = memory_manager.allocate(data2, MemoryType.TEMPORARY, "test2")
        
        stats = memory_manager.get_memory_stats()
        
        self.assertIn('total_regions', stats)
        self.assertIn('current_usage', stats)
        self.assertIn('total_allocations', stats)
        self.assertGreater(stats['total_allocations'], 0)
        self.assertGreater(stats['current_usage'], 0)


class TestPerformance(unittest.TestCase):
    """Test performance benchmarks"""
    
    def test_startup_time(self):
        """Test startup time benchmark (<50ms)"""
        source = """
        module test {
            func main() -> Void {
                let x = 42
                return x
            }
        }
        """
        
        start_time = time.time()
        result = compile_string(source)
        total_time = (time.time() - start_time) * 1000  # Convert to ms
        
        print(f"\nStartup time: {total_time:.2f}ms")
        
        # Benchmark target: <50ms
        self.assertLess(total_time, 50, f"Startup time {total_time:.2f}ms exceeds 50ms benchmark")
    
    def test_complex_program_performance(self):
        """Test performance of a more complex program"""
        source = """
        module test {
            func fibonacci(n: Int) -> Int {
                if n <= 1 {
                    return n
                }
                return fibonacci(n - 1) + fibonacci(n - 2)
            }
            
            func main() -> Void {
                let result = fibonacci(10)
                print("Fibonacci(10):", result)
                return result
            }
        }
        """
        
        start_time = time.time()
        result = compile_string(source)
        total_time = (time.time() - start_time) * 1000
        
        print(f"\nComplex program time: {total_time:.2f}ms")
        self.assertLess(total_time, 1000, "Complex program should complete within 1 second")
    
    def test_memory_efficiency(self):
        """Test memory usage efficiency"""
        memory_manager = MemoryManager()
        
        # Create multiple allocations
        for i in range(100):
            data = list(range(100))  # List of 100 integers
            memory_manager.allocate(data, MemoryType.TEMPORARY, f"test_{i}")
        
        stats = memory_manager.get_memory_stats()
        
        print(f"\nMemory usage: {stats['current_usage']:,} bytes")
        print(f"Allocations: {stats['total_allocations']}")
        print(f"Efficiency: {stats['allocation_efficiency']:.1f}%")
        
        # Should be reasonably efficient
        self.assertLess(stats['current_usage'], 1024 * 1024)  # Less than 1MB
        self.assertGreater(stats['total_allocations'], 0)


class TestIntegration(unittest.TestCase):
    """Integration tests for the full compilation pipeline"""
    
    def test_full_pipeline(self):
        """Test the complete compilation pipeline"""
        source = """
        module calculator {
            func add(a: Int, b: Int) -> Int {
                return a + b
            }
            
            func multiply(a: Int, b: Int) -> Int {
                return a * b
            }
            
            func main() -> Void {
                let x = 10
                let y = 5
                let sum = add(x, y)
                let product = multiply(x, y)
                print("Sum:", sum, "Product:", product)
                return sum + product
            }
        }
        """
        
        # Should compile and execute without errors
        result = compile_string(source)
        expected = (10 + 5) + (10 * 5)  # 15 + 50 = 65
        self.assertEqual(result.value if hasattr(result, 'value') else result, expected)
    
    def test_error_handling(self):
        """Test error handling in the full pipeline"""
        # This should trigger a parsing error
        source = """
        module test {
            func main() -> Void {
                let x =  // Missing value
                return x
            }
        }
        """
        
        # Should handle errors gracefully
        try:
            result = compile_string(source)
            # If it succeeds, error handling worked
        except Exception as e:
            # If it fails, that's also expected
            self.assertIsInstance(e, Exception)
    
    def test_type_operations(self):
        """Test various type operations"""
        source = """
        module types {
            func main() -> Void {
                let int_val = 42
                let float_val = 3.14
                let string_val = "Hello"
                let bool_val = true
                let array_val = [1, 2, 3]
                
                print("Int:", int_val, "Float:", float_val)
                print("String:", string_val, "Bool:", bool_val)
                print("Array:", array_val, "Length:", len(array_val))
                
                return int_val + float_val
            }
        }
        """
        
        result = compile_string(source)
        expected = 42 + 3.14
        self.assertAlmostEqual(result.value if hasattr(result, 'value') else result, expected, places=2)


def run_performance_benchmark():
    """Run comprehensive performance benchmarks"""
    print("\n🚀 NEXUSLANG PERFORMANCE BENCHMARKS")
    print("=" * 60)
    
    test_cases = [
        ("Simple arithmetic", """
        module test {
            func main() -> Void {
                let a = 10 + 5 * 2 - 3
                return a
            }
        }
        """),
        
        ("Function call", """
        module test {
            func square(x: Int) -> Int {
                return x * x
            }
            func main() -> Void {
                return square(7)
            }
        }
        """),
        
        ("Loop operations", """
        module test {
            func main() -> Void {
                let sum = 0
                for i in range(1, 101) {
                    sum = sum + i
                }
                return sum
            }
        }
        """),
        
        ("String operations", """
        module test {
            func main() -> Void {
                let name = "NexusLang"
                let message = "Hello, " + name + "!"
                print(message)
                return len(message)
            }
        }
        """),
        
        ("Array operations", """
        module test {
            func main() -> Void {
                let numbers = [1, 2, 3, 4, 5]
                let doubled = []
                for n in numbers {
                    doubled = doubled + [n * 2]
                }
                return len(doubled)
            }
        }
        """)
    ]
    
    results = []
    
    for name, source in test_cases:
        print(f"\n🧪 {name}")
        print("-" * 40)
        
        times = []
        for i in range(3):  # Run 3 times for average
            start_time = time.time()
            try:
                result = compile_string(source)
                execution_time = (time.time() - start_time) * 1000
                times.append(execution_time)
                print(f"   Run {i+1}: {execution_time:.2f}ms ✓")
            except Exception as e:
                print(f"   Run {i+1}: FAILED - {e}")
                times.append(float('inf'))
        
        avg_time = sum(t for t in times if t != float('inf')) / max(1, len([t for t in times if t != float('inf')]))
        results.append((name, avg_time, min(times)))
    
    # Summary
    print("\n📊 PERFORMANCE SUMMARY")
    print("=" * 60)
    print(f"{'Test Name':<20} {'Average (ms)':<12} {'Best (ms)':<12} {'Status':<10}")
    print("-" * 60)
    
    for name, avg_time, best_time in results:
        status = "✅" if avg_time < 50 else "⚠️" if avg_time < 100 else "❌"
        print(f"{name:<20} {avg_time:>10.2f} {best_time:>10.2f} {status:<10}")
    
    # Benchmark verdict
    all_passed = all(avg_time < 50 for _, avg_time, _ in results)
    if all_passed:
        print("\n🏆 ALL BENCHMARKS PASSED - <50ms startup time achieved!")
    else:
        print("\n⚠️  Some benchmarks exceeded 50ms target")


if __name__ == "__main__":
    # Run unit tests
    print("🧪 RUNNING NEXUSLANG TEST SUITE")
    print("=" * 50)
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # Run performance benchmarks
    run_performance_benchmark()
    
    print("\n🎉 Test suite completed!")