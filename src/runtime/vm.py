"""
NexusLang Virtual Machine
Executes the parsed AST in a stack-based virtual machine
"""

from typing import Any, Dict, List, Optional, Union
from src.parsing.ast import *
from src.memory.memory import Region, MemoryManager
import time


class RuntimeError(Exception):
    """Exception raised during runtime execution"""
    pass


class Value:
    """Runtime value representation"""
    
    def __init__(self, value: Any, data_type: DataType):
        self.value = value
        self.data_type = data_type
    
    def __str__(self) -> str:
        return f"{self.value}"
    
    def __repr__(self) -> str:
        return f"Value({self.value!r}, {self.data_type.name})"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Value):
            return False
        return self.value == other.value and self.data_type == other.data_type
    
    def __bool__(self) -> bool:
        if self.data_type == DataType.BOOL:
            return bool(self.value)
        elif self.data_type == DataType.INT:
            return self.value != 0
        elif self.data_type == DataType.FLOAT:
            return self.value != 0.0
        elif self.data_type == DataType.STRING:
            return len(self.value) > 0
        else:
            return bool(self.value)


class Frame:
    """Call frame for function execution"""
    
    def __init__(self, function: Function, memory_region: Region):
        self.function = function
        self.memory_region = memory_region
        self.locals: Dict[str, Value] = {}
        self.return_value: Optional[Value] = None
        self.return_address: Optional[int] = None
        self.instruction_pointer: int = 0


class VirtualMachine:
    """NexusLang Virtual Machine"""
    
    def __init__(self):
        self.memory_manager = MemoryManager()
        self.global_frame: Optional[Frame] = None
        self.call_stack: List[Frame] = []
        self.current_frame: Optional[Frame] = None
        
        # Built-in functions
        self.builtin_functions = {
            'print': self._builtin_print,
            'len': self._builtin_len,
            'range': self._builtin_range,
            'str': self._builtin_str,
            'int': self._builtin_int,
            'float': self._builtin_float,
        }
        
        # Execution statistics
        self.execution_stats = {
            'instructions_executed': 0,
            'function_calls': 0,
            'memory_allocations': 0,
        }
    
    def execute(self, program: Program) -> Any:
        """Execute a complete program"""
        start_time = time.time()
        
        try:
            # Create global frame
            global_region = self.memory_manager.create_region("global")
            self.global_frame = Frame(None, global_region)
            self.current_frame = self.global_frame
            self.call_stack.append(self.global_frame)
            
            # Execute all modules
            result = None
            for module in program.modules:
                result = self.execute_module(module)
            
            # Print execution statistics
            execution_time = (time.time() - start_time) * 1000  # Convert to ms
            print(f"\nExecution completed in {execution_time:.2f}ms")
            print(f"Instructions executed: {self.execution_stats['instructions_executed']}")
            print(f"Function calls: {self.execution_stats['function_calls']}")
            print(f"Memory allocations: {self.execution_stats['memory_allocations']}")
            
            return result
            
        except Exception as e:
            execution_time = (time.time() - start_time) * 1000
            print(f"\nExecution failed after {execution_time:.2f}ms")
            print(f"Error: {e}")
            raise
        finally:
            # Clean up all regions
            self.memory_manager.cleanup_all()
    
    def execute_module(self, module: Module) -> Any:
        """Execute a module"""
        result = None
        
        for statement in module.statements:
            result = self.execute_statement(statement)
            self.execution_stats['instructions_executed'] += 1
        
        return result
    
    def execute_statement(self, statement: ASTNode) -> Optional[Value]:
        """Execute a statement"""
        if isinstance(statement, VariableDeclaration):
            return self.execute_variable_declaration(statement)
        elif isinstance(statement, Assignment):
            return self.execute_assignment(statement)
        elif isinstance(statement, IfStatement):
            return self.execute_if_statement(statement)
        elif isinstance(statement, WhileStatement):
            return self.execute_while_statement(statement)
        elif isinstance(statement, ForStatement):
            return self.execute_for_statement(statement)
        elif isinstance(statement, ReturnStatement):
            return self.execute_return_statement(statement)
        elif isinstance(statement, Function):
            return self.execute_function_declaration(statement)
        elif isinstance(statement, Block):
            return self.execute_block(statement)
        elif isinstance(statement, (BinaryExpression, UnaryExpression, Literal, 
                                   Identifier, FunctionCall, ArrayLiteral)):
            return self.evaluate_expression(statement)
        else:
            raise RuntimeError(f"Unknown statement type: {type(statement).__name__}")
    
    def execute_variable_declaration(self, decl: VariableDeclaration) -> Optional[Value]:
        """Execute variable declaration"""
        value = None
        
        if decl.initializer:
            value = self.evaluate_expression(decl.initializer)
        
        # Store in current frame's locals
        if self.current_frame:
            self.current_frame.locals[decl.name] = value
        
        return value
    
    def execute_assignment(self, assign: Assignment) -> Value:
        """Execute assignment statement"""
        value = self.evaluate_expression(assign.value)
        
        # Find variable in scope
        if self.current_frame and assign.target.name in self.current_frame.locals:
            self.current_frame.locals[assign.target.name] = value
        elif self.global_frame and assign.target.name in self.global_frame.locals:
            self.global_frame.locals[assign.target.name] = value
        else:
            raise RuntimeError(f"Variable '{assign.target.name}' is not defined")
        
        return value
    
    def execute_if_statement(self, if_stmt: IfStatement) -> Optional[Value]:
        """Execute if statement"""
        condition = self.evaluate_expression(if_stmt.condition)
        
        if condition:
            return self.execute_block(if_stmt.then_branch)
        elif if_stmt.else_branch:
            return self.execute_block(if_stmt.else_branch)
        
        return None
    
    def execute_while_statement(self, while_stmt: WhileStatement) -> Optional[Value]:
        """Execute while loop"""
        result = None
        max_iterations = 10000  # Safety limit
        iterations = 0
        
        while iterations < max_iterations:
            condition = self.evaluate_expression(while_stmt.condition)
            
            if not condition:
                break
            
            result = self.execute_block(while_stmt.body)
            iterations += 1
        
        if iterations >= max_iterations:
            print(f"Warning: While loop exceeded {max_iterations} iterations")
        
        return result
    
    def execute_for_statement(self, for_stmt: ForStatement) -> Optional[Value]:
        """Execute for loop"""
        iterable = self.evaluate_expression(for_stmt.iterable)
        result = None
        max_iterations = 10000  # Safety limit
        iterations = 0
        
        # Convert iterable to Python list
        if iterable.data_type == DataType.ARRAY:
            items = iterable.value
        elif iterable.data_type == DataType.STRING:
            items = list(iterable.value)
        else:
            raise RuntimeError(f"Cannot iterate over {iterable.data_type.name}")
        
        for item in items:
            if iterations >= max_iterations:
                print(f"Warning: For loop exceeded {max_iterations} iterations")
                break
            
            # Set loop variable
            if self.current_frame:
                item_value = self.convert_to_value(item)
                self.current_frame.locals[for_stmt.variable] = item_value
            
            result = self.execute_block(for_stmt.body)
            iterations += 1
        
        return result
    
    def execute_return_statement(self, return_stmt: ReturnStatement) -> Optional[Value]:
        """Execute return statement"""
        if return_stmt.value:
            result = self.evaluate_expression(return_stmt.value)
            if self.current_frame:
                self.current_frame.return_value = result
            return result
        else:
            if self.current_frame:
                self.current_frame.return_value = Value(None, DataType.VOID)
            return None
    
    def execute_function_declaration(self, func: Function) -> None:
        """Handle function declaration - store in current scope"""
        if self.current_frame:
            self.current_frame.locals[func.name] = Value(func, DataType.UNKNOWN)
    
    def execute_function_call(self, call: FunctionCall) -> Value:
        """Execute function call"""
        func_name = call.function.name
        
        # Check built-in functions first
        if func_name in self.builtin_functions:
            args = [self.evaluate_expression(arg) for arg in call.arguments]
            return self.builtin_functions[func_name](args)
        
        # Look for user-defined function
        func_value = self.lookup_variable(func_name)
        if not func_value or not isinstance(func_value.value, Function):
            raise RuntimeError(f"Function '{func_name}' is not defined")
        
        function = func_value.value
        
        # Create new frame for function call
        func_region = self.memory_manager.create_region(f"function_{func_name}")
        frame = Frame(function, func_region)
        
        # Bind arguments to parameters
        for i, param in enumerate(function.parameters):
            if i < len(call.arguments):
                arg_value = self.evaluate_expression(call.arguments[i])
                frame.locals[param.name] = arg_value
        
        # Push frame to call stack
        self.call_stack.append(frame)
        self.current_frame = frame
        self.execution_stats['function_calls'] += 1
        
        try:
            # Execute function body
            result = self.execute_block(function.body)
            
            # Return value is in the frame
            return_value = frame.return_value if frame.return_value else result
            
            return return_value
        finally:
            # Pop frame from call stack
            self.call_stack.pop()
            self.current_frame = self.call_stack[-1] if self.call_stack else self.global_frame
            # Clean up function region
            self.memory_manager.cleanup_region(func_region)
    
    def execute_block(self, block: Block) -> Optional[Value]:
        """Execute a block of statements"""
        result = None
        
        for statement in block.statements:
            result = self.execute_statement(statement)
            self.execution_stats['instructions_executed'] += 1
            
            # Check if we should return (function return, etc.)
            if self.current_frame and self.current_frame.return_value is not None:
                break
        
        return result
    
    def evaluate_expression(self, expr: ASTNode) -> Value:
        """Evaluate an expression and return a Value"""
        if isinstance(expr, Literal):
            return self.evaluate_literal(expr)
        elif isinstance(expr, Identifier):
            return self.evaluate_identifier(expr)
        elif isinstance(expr, BinaryExpression):
            return self.evaluate_binary_expression(expr)
        elif isinstance(expr, UnaryExpression):
            return self.evaluate_unary_expression(expr)
        elif isinstance(expr, FunctionCall):
            return self.execute_function_call(expr)
        elif isinstance(expr, ArrayLiteral):
            return self.evaluate_array_literal(expr)
        else:
            raise RuntimeError(f"Cannot evaluate expression: {type(expr).__name__}")
    
    def evaluate_literal(self, literal: Literal) -> Value:
        """Evaluate a literal value"""
        return Value(literal.value, literal.literal_type)
    
    def evaluate_identifier(self, identifier: Identifier) -> Value:
        """Evaluate an identifier (variable lookup)"""
        value = self.lookup_variable(identifier.name)
        if value is None:
            raise RuntimeError(f"Variable '{identifier.name}' is not defined")
        return value
    
    def evaluate_binary_expression(self, binary: BinaryExpression) -> Value:
        """Evaluate a binary expression"""
        left = self.evaluate_expression(binary.left)
        right = self.evaluate_expression(binary.right)
        
        if binary.operator == '+':
            if left.data_type == DataType.STRING and right.data_type == DataType.STRING:
                return Value(str(left.value) + str(right.value), DataType.STRING)
            elif left.data_type in {DataType.INT, DataType.FLOAT} and right.data_type in {DataType.INT, DataType.FLOAT}:
                left_val = float(left.value) if left.data_type == DataType.INT else left.value
                right_val = float(right.value) if right.data_type == DataType.INT else right.value
                result_type = DataType.FLOAT if isinstance(left_val, float) or isinstance(right_val, float) else DataType.INT
                return Value(left_val + right_val, result_type)
            else:
                raise RuntimeError(f"Cannot add {left.data_type.name} and {right.data_type.name}")
        
        elif binary.operator == '-':
            if left.data_type in {DataType.INT, DataType.FLOAT} and right.data_type in {DataType.INT, DataType.FLOAT}:
                left_val = float(left.value) if left.data_type == DataType.INT else left.value
                right_val = float(right.value) if right.data_type == DataType.INT else right.value
                result_type = DataType.FLOAT if isinstance(left_val, float) or isinstance(right_val, float) else DataType.INT
                return Value(left_val - right_val, result_type)
            else:
                raise RuntimeError(f"Cannot subtract {left.data_type.name} and {right.data_type.name}")
        
        elif binary.operator == '*':
            if left.data_type in {DataType.INT, DataType.FLOAT} and right.data_type in {DataType.INT, DataType.FLOAT}:
                left_val = float(left.value) if left.data_type == DataType.INT else left.value
                right_val = float(right.value) if right.data_type == DataType.INT else right.value
                result_type = DataType.FLOAT if isinstance(left_val, float) or isinstance(right_val, float) else DataType.INT
                return Value(left_val * right_val, result_type)
            else:
                raise RuntimeError(f"Cannot multiply {left.data_type.name} and {right.data_type.name}")
        
        elif binary.operator == '/':
            if left.data_type in {DataType.INT, DataType.FLOAT} and right.data_type in {DataType.INT, DataType.FLOAT}:
                left_val = float(left.value) if left.data_type == DataType.INT else left.value
                right_val = float(right.value) if right.data_type == DataType.INT else right.value
                if right_val == 0:
                    raise RuntimeError("Division by zero")
                return Value(left_val / right_val, DataType.FLOAT)
            else:
                raise RuntimeError(f"Cannot divide {left.data_type.name} and {right.data_type.name}")
        
        elif binary.operator == '%':
            if left.data_type == DataType.INT and right.data_type == DataType.INT:
                if right.value == 0:
                    raise RuntimeError("Modulo by zero")
                return Value(left.value % right.value, DataType.INT)
            else:
                raise RuntimeError(f"Cannot apply modulo to {left.data_type.name} and {right.data_type.name}")
        
        elif binary.operator in {'==', '!=', '<', '>', '<=', '>='}:
            # Comparison operators
            if left.data_type in {DataType.INT, DataType.FLOAT} and right.data_type in {DataType.INT, DataType.FLOAT}:
                left_val = float(left.value) if left.data_type == DataType.INT else left.value
                right_val = float(right.value) if right.data_type == DataType.INT else right.value
                
                if binary.operator == '==':
                    result = left_val == right_val
                elif binary.operator == '!=':
                    result = left_val != right_val
                elif binary.operator == '<':
                    result = left_val < right_val
                elif binary.operator == '>':
                    result = left_val > right_val
                elif binary.operator == '<=':
                    result = left_val <= right_val
                elif binary.operator == '>=':
                    result = left_val >= right_val
                
                return Value(result, DataType.BOOL)
            elif left.data_type == DataType.STRING and right.data_type == DataType.STRING:
                left_val = str(left.value)
                right_val = str(right.value)
                
                if binary.operator == '==':
                    result = left_val == right_val
                elif binary.operator == '!=':
                    result = left_val != right_val
                elif binary.operator == '<':
                    result = left_val < right_val
                elif binary.operator == '>':
                    result = left_val > right_val
                elif binary.operator == '<=':
                    result = left_val <= right_val
                elif binary.operator == '>=':
                    result = left_val >= right_val
                
                return Value(result, DataType.BOOL)
            else:
                raise RuntimeError(f"Cannot compare {left.data_type.name} and {right.data_type.name}")
        
        elif binary.operator == '&&':
            if left.data_type == DataType.BOOL and right.data_type == DataType.BOOL:
                return Value(bool(left.value) and bool(right.value), DataType.BOOL)
            else:
                raise RuntimeError(f"Cannot apply && to {left.data_type.name} and {right.data_type.name}")
        
        elif binary.operator == '||':
            if left.data_type == DataType.BOOL and right.data_type == DataType.BOOL:
                return Value(bool(left.value) or bool(right.value), DataType.BOOL)
            else:
                raise RuntimeError(f"Cannot apply || to {left.data_type.name} and {right.data_type.name}")
        
        else:
            raise RuntimeError(f"Unknown binary operator: {binary.operator}")
    
    def evaluate_unary_expression(self, unary: UnaryExpression) -> Value:
        """Evaluate a unary expression"""
        operand = self.evaluate_expression(unary.operand)
        
        if unary.operator == '-':
            if operand.data_type in {DataType.INT, DataType.FLOAT}:
                result_value = -float(operand.value) if operand.data_type == DataType.FLOAT else -operand.value
                result_type = DataType.FLOAT if isinstance(result_value, float) else DataType.INT
                return Value(result_value, result_type)
            else:
                raise RuntimeError(f"Cannot negate {operand.data_type.name}")
        
        elif unary.operator == '!':
            if operand.data_type == DataType.BOOL:
                return Value(not bool(operand.value), DataType.BOOL)
            else:
                raise RuntimeError(f"Cannot apply ! to {operand.data_type.name}")
        
        else:
            raise RuntimeError(f"Unknown unary operator: {unary.operator}")
    
    def evaluate_array_literal(self, array: ArrayLiteral) -> Value:
        """Evaluate an array literal"""
        elements = [self.evaluate_expression(element).value for element in array.elements]
        return Value(elements, DataType.ARRAY)
    
    def lookup_variable(self, name: str) -> Optional[Value]:
        """Look up a variable in the current scope"""
        # Check current frame first
        if self.current_frame and name in self.current_frame.locals:
            return self.current_frame.locals[name]
        
        # Check global frame
        if self.global_frame and name in self.global_frame.locals:
            return self.global_frame.locals[name]
        
        return None
    
    def convert_to_value(self, value: Any) -> Value:
        """Convert a Python value to a NexusLang Value"""
        if isinstance(value, int):
            return Value(value, DataType.INT)
        elif isinstance(value, float):
            return Value(value, DataType.FLOAT)
        elif isinstance(value, str):
            return Value(value, DataType.STRING)
        elif isinstance(value, bool):
            return Value(value, DataType.BOOL)
        elif isinstance(value, list):
            return Value(value, DataType.ARRAY)
        else:
            return Value(value, DataType.UNKNOWN)
    
    # Built-in functions
    def _builtin_print(self, args: List[Value]) -> Value:
        """Built-in print function"""
        if len(args) == 0:
            print()
            return Value(None, DataType.VOID)
        
        values = [str(arg.value) for arg in args]
        print(' '.join(values))
        return Value(None, DataType.VOID)
    
    def _builtin_len(self, args: List[Value]) -> Value:
        """Built-in length function"""
        if len(args) != 1:
            raise RuntimeError("len() takes exactly 1 argument")
        
        arg = args[0]
        if arg.data_type == DataType.STRING:
            return Value(len(arg.value), DataType.INT)
        elif arg.data_type == DataType.ARRAY:
            return Value(len(arg.value), DataType.INT)
        else:
            raise RuntimeError(f"len() not supported for {arg.data_type.name}")
    
    def _builtin_range(self, args: List[Value]) -> Value:
        """Built-in range function"""
        if len(args) == 1:
            end = args[0].value
            if end < 0:
                end = 0
            return Value(list(range(end)), DataType.ARRAY)
        elif len(args) == 2:
            start, end = args[0].value, args[1].value
            if start > end:
                start, end = end, start
            return Value(list(range(start, end)), DataType.ARRAY)
        else:
            raise RuntimeError("range() takes 1 or 2 arguments")
    
    def _builtin_str(self, args: List[Value]) -> Value:
        """Built-in string conversion"""
        if len(args) != 1:
            raise RuntimeError("str() takes exactly 1 argument")
        
        return Value(str(args[0].value), DataType.STRING)
    
    def _builtin_int(self, args: List[Value]) -> Value:
        """Built-in integer conversion"""
        if len(args) != 1:
            raise RuntimeError("int() takes exactly 1 argument")
        
        try:
            return Value(int(args[0].value), DataType.INT)
        except ValueError:
            raise RuntimeError(f"Cannot convert {args[0].value} to int")
    
    def _builtin_float(self, args: List[Value]) -> Value:
        """Built-in float conversion"""
        if len(args) != 1:
            raise RuntimeError("float() takes exactly 1 argument")
        
        try:
            return Value(float(args[0].value), DataType.FLOAT)
        except ValueError:
            raise RuntimeError(f"Cannot convert {args[0].value} to float")


# Convenience function
def execute_program(program: Program) -> Any:
    """Execute a program using the virtual machine"""
    vm = VirtualMachine()
    return vm.execute(program)


if __name__ == "__main__":
    # Test the virtual machine
    from src.lexical.lexer import Lexer
    from src.parsing.parser import Parser
    
    test_code = """
    module test {
        func main() -> Void {
            let x = 42
            let y = 3.14
            let message = "Hello, World!"
            print("x =", x)
            print("y =", y) 
            print("message =", message)
            return x + y
        }
    }
    """
    
    try:
        lexer = Lexer(test_code)
        parser = Parser(lexer)
        ast = parser.parse(test_code)
        
        result = execute_program(ast)
        print(f"\nProgram result: {result}")
        
    except Exception as e:
        print(f"Execution failed: {e}")