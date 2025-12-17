"""
NexusLang Abstract Syntax Tree (AST) Definitions
Represents the parsed structure of NexusLang programs
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Union, Any
from enum import Enum, auto
from dataclasses import dataclass


class NodeType(Enum):
    """Types of AST nodes"""
    PROGRAM = auto()
    MODULE = auto()
    FUNCTION = auto()
    VARIABLE_DECLARATION = auto()
    ASSIGNMENT = auto()
    BINARY_EXPRESSION = auto()
    UNARY_EXPRESSION = auto()
    LITERAL = auto()
    IDENTIFIER = auto()
    FUNCTION_CALL = auto()
    IF_STATEMENT = auto()
    WHILE_STATEMENT = auto()
    FOR_STATEMENT = auto()
    RETURN_STATEMENT = auto()
    BLOCK = auto()
    PARAMETER = auto()
    TYPE_ANNOTATION = auto()
    ARRAY_LITERAL = auto()
    MAP_LITERAL = auto()


class DataType(Enum):
    """Built-in data types"""
    VOID = auto()
    INT = auto()
    FLOAT = auto()
    STRING = auto()
    BOOL = auto()
    ARRAY = auto()
    MAP = auto()
    OPTIONAL = auto()
    UNKNOWN = auto()


@dataclass
class Position:
    """Source code position information"""
    line: int
    column: int
    filename: Optional[str] = None


class ASTNode(ABC):
    """Base class for all AST nodes"""
    
    def __init__(self, node_type: NodeType, position: Optional[Position] = None):
        self.node_type = node_type
        self.position = position
        self.children: List['ASTNode'] = []
        self.parent: Optional['ASTNode'] = None
    
    def add_child(self, child: 'ASTNode') -> None:
        """Add a child node and set parent relationship"""
        self.children.append(child)
        child.parent = self
    
    def accept(self, visitor: 'ASTVisitor') -> Any:
        """Accept a visitor for traversal"""
        return visitor.visit(self)
    
    @abstractmethod
    def get_children(self) -> List['ASTNode']:
        """Get child nodes for traversal"""
        pass
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}()"


class Program(ASTNode):
    """Root node representing the entire program"""
    
    def __init__(self, modules: List['Module'], position: Optional[Position] = None):
        super().__init__(NodeType.PROGRAM, position)
        self.modules = modules
        for module in modules:
            self.add_child(module)
    
    def get_children(self) -> List['ASTNode']:
        return self.modules.copy()
    
    def __repr__(self) -> str:
        return f"Program(modules={len(self.modules)})"


class Module(ASTNode):
    """Module declaration"""
    
    def __init__(self, name: str, statements: List[ASTNode], position: Optional[Position] = None):
        super().__init__(NodeType.MODULE, position)
        self.name = name
        self.statements = statements
        for statement in statements:
            self.add_child(statement)
    
    def get_children(self) -> List['ASTNode']:
        return self.statements.copy()
    
    def __repr__(self) -> str:
        return f"Module('{self.name}')"


class Function(ASTNode):
    """Function declaration"""
    
    def __init__(self, name: str, parameters: List['Parameter'], 
                 return_type: DataType, body: 'Block', 
                 position: Optional[Position] = None):
        super().__init__(NodeType.FUNCTION, position)
        self.name = name
        self.parameters = parameters
        self.return_type = return_type
        self.body = body
        self.add_child(body)
        for param in parameters:
            self.add_child(param)
    
    def get_children(self) -> List['ASTNode']:
        return [self.body] + self.parameters
    
    def __repr__(self) -> str:
        return f"Function('{self.name}', {len(self.parameters)} params)"


class Parameter(ASTNode):
    """Function parameter"""
    
    def __init__(self, name: str, param_type: DataType, position: Optional[Position] = None):
        super().__init__(NodeType.PARAMETER, position)
        self.name = name
        self.param_type = param_type
    
    def get_children(self) -> List['ASTNode']:
        return []
    
    def __repr__(self) -> str:
        return f"Parameter('{self.name}': {self.param_type.name})"


class VariableDeclaration(ASTNode):
    """Variable declaration (let/var)"""
    
    def __init__(self, name: str, var_type: Optional[DataType], 
                 initializer: Optional[ASTNode], is_const: bool = True,
                 position: Optional[Position] = None):
        super().__init__(NodeType.VARIABLE_DECLARATION, position)
        self.name = name
        self.var_type = var_type
        self.initializer = initializer
        self.is_const = is_const
        if initializer:
            self.add_child(initializer)
    
    def get_children(self) -> List['ASTNode']:
        return [self.initializer] if self.initializer else []
    
    def __repr__(self) -> str:
        const_str = "const" if self.is_const else "var"
        type_str = f": {self.var_type.name}" if self.var_type else ""
        return f"VariableDeclaration({const_str} {self.name}{type_str})"


class Assignment(ASTNode):
    """Variable assignment"""
    
    def __init__(self, target: 'Identifier', value: ASTNode, 
                 position: Optional[Position] = None):
        super().__init__(NodeType.ASSIGNMENT, position)
        self.target = target
        self.value = value
        self.add_child(target)
        self.add_child(value)
    
    def get_children(self) -> List['ASTNode']:
        return [self.target, self.value]
    
    def __repr__(self) -> str:
        return f"Assignment({self.target} = {self.value})"


class BinaryExpression(ASTNode):
    """Binary operation expression"""
    
    def __init__(self, operator: str, left: ASTNode, right: ASTNode, 
                 position: Optional[Position] = None):
        super().__init__(NodeType.BINARY_EXPRESSION, position)
        self.operator = operator
        self.left = left
        self.right = right
        self.add_child(left)
        self.add_child(right)
    
    def get_children(self) -> List['ASTNode']:
        return [self.left, self.right]
    
    def __repr__(self) -> str:
        return f"BinaryExpression({self.left} {self.operator} {self.right})"


class UnaryExpression(ASTNode):
    """Unary operation expression"""
    
    def __init__(self, operator: str, operand: ASTNode, 
                 position: Optional[Position] = None):
        super().__init__(NodeType.UNARY_EXPRESSION, position)
        self.operator = operator
        self.operand = operand
        self.add_child(operand)
    
    def get_children(self) -> List['ASTNode']:
        return [self.operand]
    
    def __repr__(self) -> str:
        return f"UnaryExpression({self.operator}{self.operand})"


class Literal(ASTNode):
    """Literal value (number, string, boolean)"""
    
    def __init__(self, value: Union[int, float, str, bool], literal_type: DataType,
                 position: Optional[Position] = None):
        super().__init__(NodeType.LITERAL, position)
        self.value = value
        self.literal_type = literal_type
    
    def get_children(self) -> List['ASTNode']:
        return []
    
    def __repr__(self) -> str:
        return f"Literal({self.value!r})"


class Identifier(ASTNode):
    """Variable/function identifier"""
    
    def __init__(self, name: str, position: Optional[Position] = None):
        super().__init__(NodeType.IDENTIFIER, position)
        self.name = name
    
    def get_children(self) -> List['ASTNode']:
        return []
    
    def __repr__(self) -> str:
        return f"Identifier('{self.name}')"


class FunctionCall(ASTNode):
    """Function call expression"""
    
    def __init__(self, function: 'Identifier', arguments: List[ASTNode], 
                 position: Optional[Position] = None):
        super().__init__(NodeType.FUNCTION_CALL, position)
        self.function = function
        self.arguments = arguments
        self.add_child(function)
        for arg in arguments:
            self.add_child(arg)
    
    def get_children(self) -> List['ASTNode']:
        return [self.function] + self.arguments
    
    def __repr__(self) -> str:
        return f"FunctionCall({self.function}({len(self.arguments)} args))"


class IfStatement(ASTNode):
    """If-else statement"""
    
    def __init__(self, condition: ASTNode, then_branch: 'Block', 
                 else_branch: Optional['Block'] = None, 
                 position: Optional[Position] = None):
        super().__init__(NodeType.IF_STATEMENT, position)
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch
        self.add_child(condition)
        self.add_child(then_branch)
        if else_branch:
            self.add_child(else_branch)
    
    def get_children(self) -> List['ASTNode']:
        children = [self.condition, self.then_branch]
        if self.else_branch:
            children.append(self.else_branch)
        return children
    
    def __repr__(self) -> str:
        else_str = f", {self.else_branch}" if self.else_branch else ""
        return f"IfStatement({self.condition}{else_str})"


class WhileStatement(ASTNode):
    """While loop statement"""
    
    def __init__(self, condition: ASTNode, body: 'Block', 
                 position: Optional[Position] = None):
        super().__init__(NodeType.WHILE_STATEMENT, position)
        self.condition = condition
        self.body = body
        self.add_child(condition)
        self.add_child(body)
    
    def get_children(self) -> List['ASTNode']:
        return [self.condition, self.body]
    
    def __repr__(self) -> str:
        return f"WhileStatement({self.condition})"


class ForStatement(ASTNode):
    """For loop statement"""
    
    def __init__(self, variable: str, iterable: ASTNode, body: 'Block', 
                 position: Optional[Position] = None):
        super().__init__(NodeType.FOR_STATEMENT, position)
        self.variable = variable
        self.iterable = iterable
        self.body = body
        self.add_child(iterable)
        self.add_child(body)
    
    def get_children(self) -> List['ASTNode']:
        return [self.iterable, self.body]
    
    def __repr__(self) -> str:
        return f"ForStatement({self.variable} in {self.iterable})"


class ReturnStatement(ASTNode):
    """Return statement"""
    
    def __init__(self, value: Optional[ASTNode], position: Optional[Position] = None):
        super().__init__(NodeType.RETURN_STATEMENT, position)
        self.value = value
        if value:
            self.add_child(value)
    
    def get_children(self) -> List['ASTNode']:
        return [self.value] if self.value else []
    
    def __repr__(self) -> str:
        return f"ReturnStatement({self.value})"


class Block(ASTNode):
    """Block of statements"""
    
    def __init__(self, statements: List[ASTNode], position: Optional[Position] = None):
        super().__init__(NodeType.BLOCK, position)
        self.statements = statements
        for statement in statements:
            self.add_child(statement)
    
    def get_children(self) -> List['ASTNode']:
        return self.statements.copy()
    
    def __repr__(self) -> str:
        return f"Block({len(self.statements)} statements)"


class ArrayLiteral(ASTNode):
    """Array literal"""
    
    def __init__(self, elements: List[ASTNode], element_type: Optional[DataType] = None,
                 position: Optional[Position] = None):
        super().__init__(NodeType.ARRAY_LITERAL, position)
        self.elements = elements
        self.element_type = element_type
        for element in elements:
            self.add_child(element)
    
    def get_children(self) -> List['ASTNode']:
        return self.elements.copy()
    
    def __repr__(self) -> str:
        return f"ArrayLiteral({len(self.elements)} elements)"


class MapLiteral(ASTNode):
    """Map/dictionary literal"""
    
    def __init__(self, entries: List[tuple[ASTNode, ASTNode]], 
                 key_type: Optional[DataType] = None,
                 value_type: Optional[DataType] = None,
                 position: Optional[Position] = None):
        super().__init__(NodeType.MAP_LITERAL, position)
        self.entries = entries  # List of (key, value) tuples
        self.key_type = key_type
        self.value_type = value_type
        for key, value in entries:
            self.add_child(key)
            self.add_child(value)
    
    def get_children(self) -> List['ASTNode']:
        children = []
        for key, value in self.entries:
            children.extend([key, value])
        return children
    
    def __repr__(self) -> str:
        return f"MapLiteral({len(self.entries)} entries)"


class ASTVisitor(ABC):
    """Visitor pattern for AST traversal"""
    
    @abstractmethod
    def visit(self, node: ASTNode) -> Any:
        """Visit a node and return result"""
        pass
    
    def visit_program(self, node: Program) -> Any:
        """Visit program node"""
        return self.visit_children(node)
    
    def visit_module(self, node: Module) -> Any:
        """Visit module node"""
        return self.visit_children(node)
    
    def visit_function(self, node: Function) -> Any:
        """Visit function node"""
        return self.visit_children(node)
    
    def visit_variable_declaration(self, node: VariableDeclaration) -> Any:
        """Visit variable declaration node"""
        return self.visit_children(node)
    
    def visit_assignment(self, node: Assignment) -> Any:
        """Visit assignment node"""
        return self.visit_children(node)
    
    def visit_binary_expression(self, node: BinaryExpression) -> Any:
        """Visit binary expression node"""
        return self.visit_children(node)
    
    def visit_unary_expression(self, node: UnaryExpression) -> Any:
        """Visit unary expression node"""
        return self.visit_children(node)
    
    def visit_literal(self, node: Literal) -> Any:
        """Visit literal node"""
        return self.visit_children(node)
    
    def visit_identifier(self, node: Identifier) -> Any:
        """Visit identifier node"""
        return self.visit_children(node)
    
    def visit_function_call(self, node: FunctionCall) -> Any:
        """Visit function call node"""
        return self.visit_children(node)
    
    def visit_if_statement(self, node: IfStatement) -> Any:
        """Visit if statement node"""
        return self.visit_children(node)
    
    def visit_while_statement(self, node: WhileStatement) -> Any:
        """Visit while statement node"""
        return self.visit_children(node)
    
    def visit_for_statement(self, node: ForStatement) -> Any:
        """Visit for statement node"""
        return self.visit_children(node)
    
    def visit_return_statement(self, node: ReturnStatement) -> Any:
        """Visit return statement node"""
        return self.visit_children(node)
    
    def visit_block(self, node: Block) -> Any:
        """Visit block node"""
        return self.visit_children(node)
    
    def visit_array_literal(self, node: ArrayLiteral) -> Any:
        """Visit array literal node"""
        return self.visit_children(node)
    
    def visit_map_literal(self, node: MapLiteral) -> Any:
        """Visit map literal node"""
        return self.visit_children(node)
    
    def visit_children(self, node: ASTNode) -> Any:
        """Visit all children of a node"""
        results = []
        for child in node.get_children():
            result = self.visit(child)
            results.append(result)
        return results


class ASTPrinter(ASTVisitor):
    """Print AST in a readable tree format"""
    
    def __init__(self):
        self.indent_level = 0
    
    def visit(self, node: ASTNode) -> str:
        """Visit node and return string representation"""
        return super().visit(node)
    
    def _format_node(self, node: ASTNode) -> str:
        """Format a single node with proper indentation"""
        indent = "  " * self.indent_level
        node_repr = repr(node)
        return f"{indent}{node_repr}"
    
    def visit_children(self, node: ASTNode) -> str:
        """Visit all children with proper indentation"""
        result = [self._format_node(node)]
        self.indent_level += 1
        
        for child in node.get_children():
            child_result = self.visit(child)
            result.append(child_result)
        
        self.indent_level -= 1
        return "\n".join(result)


# Utility functions for AST construction
def create_position(line: int, column: int, filename: Optional[str] = None) -> Position:
    """Create a position object"""
    return Position(line, column, filename)


def create_literal(value: Union[int, float, str, bool]) -> Literal:
    """Create appropriate literal based on Python type"""
    if isinstance(value, int):
        return Literal(value, DataType.INT)
    elif isinstance(value, float):
        return Literal(value, DataType.FLOAT)
    elif isinstance(value, str):
        return Literal(value, DataType.STRING)
    elif isinstance(value, bool):
        return Literal(value, DataType.BOOL)
    else:
        raise ValueError(f"Unsupported literal type: {type(value)}")


if __name__ == "__main__":
    # Test AST construction
    pos = create_position(1, 1)
    
    # Create a simple program: let x = 42
    literal = create_literal(42)
    identifier = Identifier("x", pos)
    var_decl = VariableDeclaration("x", DataType.INT, literal, True, pos)
    
    print("AST Node Test:")
    print(f"Literal: {literal}")
    print(f"Identifier: {identifier}")
    print(f"Variable Declaration: {var_decl}")
    
    # Test AST printing
    printer = ASTPrinter()
    print(f"\nAST Tree:\n{printer.visit(var_decl)}")