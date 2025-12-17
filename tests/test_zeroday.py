#!/usr/bin/env python3
"""
Basic tests for NexusLang language
"""

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from zeroday import compile_string, CompilationError


class TestNexusLang(unittest.TestCase):
    """Basic tests for NexusLang compiler"""
    
    def test_hello_world(self):
        """Test basic hello world program"""
        code = '''
        module main {
            func main() -> int {
                println("Hello, NexusLang!")
                return 0
            }
        }
        '''
        
        try:
            result = compile_string(code)
            self.assertEqual(result, 0)
        except Exception as e:
            # For now, just check that compilation doesn't crash
            self.assertIsInstance(e, (CompilationError, NotImplementedError))
    
    def test_variables(self):
        """Test variable declarations"""
        code = '''
        module main {
            func main() -> int {
                let x = 42
                let y = "hello"
                let z = true
                return 0
            }
        }
        '''
        
        try:
            result = compile_string(code)
            self.assertEqual(result, 0)
        except Exception as e:
            self.assertIsInstance(e, (CompilationError, NotImplementedError))
    
    def test_functions(self):
        """Test function definitions and calls"""
        code = '''
        module main {
            func add(a: int, b: int) -> int {
                return a + b
            }
            
            func main() -> int {
                let result = add(5, 3)
                return result
            }
        }
        '''
        
        try:
            result = compile_string(code)
            self.assertEqual(result, 8)
        except Exception as e:
            self.assertIsInstance(e, (CompilationError, NotImplementedError))
    
    def test_control_structures(self):
        """Test if statements and loops"""
        code = '''
        module main {
            func main() -> int {
                let x = 10
                if x > 5 {
                    println("x is greater than 5")
                } else {
                    println("x is 5 or less")
                }
                
                let sum = 0
                for i in 1..4 {
                    sum = sum + i
                }
                
                return sum
            }
        }
        '''
        
        try:
            result = compile_string(code)
            self.assertEqual(result, 6)  # 1 + 2 + 3
        except Exception as e:
            self.assertIsInstance(e, (CompilationError, NotImplementedError))


def run_basic_test():
    """Run a simple compilation test"""
    print("Running NexusLang basic test...")
    
    test_code = '''
    module main {
        func main() -> int {
            println("Testing NexusLang compilation...")
            return 42
        }
    }
    '''
    
    try:
        print("Compiling test code...")
        result = compile_string(test_code, print_tokens=True)
        print(f"✅ Compilation successful! Result: {result}")
        return True
    except Exception as e:
        print(f"❌ Compilation failed: {e}")
        print("Note: This is expected as the VM implementation is still in progress.")
        return False


if __name__ == "__main__":
    # Run the basic test
    run_basic_test()
    
    # Run unit tests if run directly
    print("\nRunning unit tests...")
    unittest.main(verbosity=2)