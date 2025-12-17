"""
NexusLang Recursive Descent Parser
Converts token stream into Abstract Syntax Tree (AST)
"""

from typing import List, Optional, Any
from src.lexical.lexer import Lexer, Token, TokenType
from src.parsing.ast import *
from src.lexical.lexer import LexicalError


class ParseError(Exception):
    """Exception raised when parsing fails"""
    def __init__(self, message: str, token: Optional[Token] = None):
        self.message = message
        self.token = token
        if token:
            super().__init__(f"Parse error at line {token.line}, column {token.column}: {message}")
        else:
            super().__init__(f"Parse error: {message}")


class Parser:
    """NexusLang Recursive Descent Parser"""
    
    def __init__(self, lexer: Lexer):
        self.lexer = lexer
        self.tokens: List[Token] = []
        self.current = 0
        self.errors: List[ParseError] = []
    
    def parse(self, source: str) -> Program:
        """Parse source code into AST"""
        # Tokenize the source
        self.tokens = self.lexer.tokenize()
        self.current = 0
        self.errors = []
        
        # Parse the program
        modules = []
        safety_count = 0
        max_safety = 1000  # Prevent infinite loops
        
        while not self.is_at_end() and safety_count < max_safety:
            safety_count += 1
            try:
                module = self.parse_module()
                if module:
                    modules.append(module)
            except ParseError as e:
                self.errors.append(e)
                self.synchronize()
        
        if self.errors:
            raise ParseError(f"Parsing failed with {len(self.errors)} errors")
        
        return Program(modules)
    
    def parse_module(self) -> Optional[Module]:
        """Parse module declaration"""
        if not self.check(TokenType.MODULE):
            return None
        
        # Consume 'module' keyword
        module_token = self.advance()
        
        # Parse module name
        if not self.check(TokenType.IDENTIFIER):
            raise ParseError("Expected module name", self.peek())
        
        name_token = self.advance()
        name = name_token.value
        
        # Parse opening brace
        if not self.consume(TokenType.LEFT_BRACE, "Expected '{' after module name"):
            self.synchronize_to_delimiter()
            return None
        
        # Parse module body
        statements = []
        safety_count = 0
        max_safety = 1000  # Prevent infinite loops
        
        while not self.check(TokenType.RIGHT_BRACE) and not self.is_at_end() and safety_count < max_safety:
            safety_count += 1
            statement = self.parse_statement()
            if statement:
                statements.append(statement)
        
        # Parse closing brace
        if not self.consume(TokenType.RIGHT_BRACE, "Expected '}' at end of module"):
            self.synchronize_to_delimiter()
        
        position = create_position(module_token.line, module_token.column)
        return Module(name, statements, position)
    
    def parse_statement(self) -> Optional[ASTNode]:
        """Parse a statement"""
        try:
            if self.match(TokenType.LET, TokenType.VAR):
                return self.parse_variable_declaration()
            elif self.check(TokenType.IDENTIFIER):
                # Could be assignment or function call
                if self.peek_next().type == TokenType.ASSIGN:
                    return self.parse_assignment()
                else:
                    return self.parse_expression_statement()
            elif self.check(TokenType.IF):
                return self.parse_if_statement()
            elif self.check(TokenType.WHILE):
                return self.parse_while_statement()
            elif self.check(TokenType.FOR):
                return self.parse_for_statement()
            elif self.check(TokenType.RETURN):
                return self.parse_return_statement()
            elif self.check(TokenType.LEFT_BRACE):
                return self.parse_block()
            elif self.check(TokenType.FUNC):
                return self.parse_function_declaration()
            else:
                # Skip unexpected tokens and try to recover
                self.advance()
                return None
        except ParseError as e:
            self.errors.append(e)
            self.synchronize()
            return None
    
    def parse_variable_declaration(self) -> VariableDeclaration:
        """Parse variable declaration (let/var)"""
        is_const = self.match(TokenType.LET)
        if not is_const and not self.match(TokenType.VAR):
            raise ParseError("Expected 'let' or 'var' for variable declaration")
        
        # Parse variable name
        if not self.check(TokenType.IDENTIFIER):
            raise ParseError("Expected variable name", self.peek())
        
        name_token = self.advance()
        name = name_token.value
        
        # Parse optional type annotation
        var_type = None
        if self.consume(TokenType.COLON, None):  # : used as type annotation
            var_type = self.parse_type()
        
        # Parse optional initializer
        initializer = None
        if self.consume(TokenType.ASSIGN, None):
            initializer = self.parse_expression()
        
        # Consume semicolon
        self.consume(TokenType.SEMICOLON, "Expected ';' after variable declaration")
        
        position = create_position(name_token.line, name_token.column)
        return VariableDeclaration(name, var_type, initializer, is_const, position)
    
    def parse_assignment(self) -> Assignment:
        """Parse assignment statement"""
        name_token = self.advance()  # IDENTIFIER
        
        # Consume '='
        self.consume(TokenType.ASSIGN, "Expected '=' in assignment")
        
        # Parse value
        value = self.parse_expression()
        
        # Consume semicolon
        self.consume(TokenType.SEMICOLON, "Expected ';' after assignment")
        
        position = create_position(name_token.line, name_token.column)
        identifier = Identifier(name_token.value, position)
        return Assignment(identifier, value, position)
    
    def parse_if_statement(self) -> IfStatement:
        """Parse if statement"""
        if_token = self.advance()
        
        # Consume '('
        self.consume(TokenType.LEFT_PAREN, "Expected '(' after 'if'")
        
        # Parse condition
        condition = self.parse_expression()
        
        # Consume ')'
        self.consume(TokenType.RIGHT_PAREN, "Expected ')' after if condition")
        
        # Parse then branch
        then_branch = self.parse_block_or_statement()
        
        # Parse optional else branch
        else_branch = None
        if self.match(TokenType.ELSE):
            else_branch = self.parse_block_or_statement()
        
        position = create_position(if_token.line, if_token.column)
        return IfStatement(condition, then_branch, else_branch, position)
    
    def parse_while_statement(self) -> WhileStatement:
        """Parse while statement"""
        while_token = self.advance()
        
        # Consume '('
        self.consume(TokenType.LEFT_PAREN, "Expected '(' after 'while'")
        
        # Parse condition
        condition = self.parse_expression()
        
        # Consume ')'
        self.consume(TokenType.RIGHT_PAREN, "Expected ')' after while condition")
        
        # Parse body
        body = self.parse_block_or_statement()
        
        position = create_position(while_token.line, while_token.column)
        return WhileStatement(condition, body, position)
    
    def parse_for_statement(self) -> ForStatement:
        """Parse for statement"""
        for_token = self.advance()
        
        # Consume '('
        self.consume(TokenType.LEFT_PAREN, "Expected '(' after 'for'")
        
        # Parse variable name
        if not self.check(TokenType.IDENTIFIER):
            raise ParseError("Expected variable name in for loop", self.peek())
        
        variable_token = self.advance()
        variable = variable_token.value
        
        # Consume 'in'
        self.consume(TokenType.IN, "Expected 'in' in for loop")
        
        # Parse iterable
        iterable = self.parse_expression()
        
        # Consume ')'
        self.consume(TokenType.RIGHT_PAREN, "Expected ')' after for loop")
        
        # Parse body
        body = self.parse_block_or_statement()
        
        position = create_position(for_token.line, for_token.column)
        return ForStatement(variable, iterable, body, position)
    
    def parse_return_statement(self) -> ReturnStatement:
        """Parse return statement"""
        return_token = self.advance()
        
        # Parse optional return value
        value = None
        if not self.check(TokenType.SEMICOLON):
            value = self.parse_expression()
        
        # Consume semicolon
        self.consume(TokenType.SEMICOLON, "Expected ';' after return statement")
        
        position = create_position(return_token.line, return_token.column)
        return ReturnStatement(value, position)
    
    def parse_function_declaration(self) -> Function:
        """Parse function declaration"""
        func_token = self.advance()
        
        # Parse function name
        if not self.check(TokenType.IDENTIFIER):
            raise ParseError("Expected function name", self.peek())
        
        name_token = self.advance()
        name = name_token.value
        
        # Consume '('
        self.consume(TokenType.LEFT_PAREN, "Expected '(' after function name")
        
        # Parse parameters
        parameters = []
        if not self.check(TokenType.RIGHT_PAREN):
            parameters = self.parse_parameter_list()
        
        # Consume ')'
        self.consume(TokenType.RIGHT_PAREN, "Expected ')' after function parameters")
        
        # Parse return type
        return_type = DataType.VOID
        if self.consume(TokenType.ARROW, None):
            return_type = self.parse_type()
        
        # Parse function body
        body = self.parse_block()
        
        position = create_position(func_token.line, func_token.column)
        return Function(name, parameters, return_type, body, position)
    
    def parse_parameter_list(self) -> List[Parameter]:
        """Parse comma-separated parameter list"""
        parameters = []
        
        while True:
            if not self.check(TokenType.IDENTIFIER):
                raise ParseError("Expected parameter name", self.peek())
            
            name_token = self.advance()
            name = name_token.value
            
            # Parse optional type annotation
            param_type = DataType.UNKNOWN
            if self.consume(TokenType.COLON, None):  # : used as type annotation
                param_type = self.parse_type()
            
            position = create_position(name_token.line, name_token.column)
            parameters.append(Parameter(name, param_type, position))
            
            # Break if no more parameters
            if not self.consume(TokenType.COMMA, None):
                break
        
        return parameters
    
    def parse_block(self) -> Block:
        """Parse block of statements"""
        # Consume opening brace
        self.consume(TokenType.LEFT_BRACE, "Expected '{' to start block")
        
        # Parse statements until closing brace
        statements = []
        safety_count = 0
        max_safety = 1000  # Prevent infinite loops
        
        while not self.check(TokenType.RIGHT_BRACE) and not self.is_at_end() and safety_count < max_safety:
            safety_count += 1
            statement = self.parse_statement()
            if statement:
                statements.append(statement)
        
        # Consume closing brace
        self.consume(TokenType.RIGHT_BRACE, "Expected '}' to end block")
        
        # Find the opening brace token for position
        brace_token = None
        for i in range(self.current - 1, -1, -1):
            if self.tokens[i].type == TokenType.LEFT_BRACE:
                brace_token = self.tokens[i]
                break
        
        position = create_position(brace_token.line, brace_token.column) if brace_token else None
        return Block(statements, position)
    
    def parse_block_or_statement(self) -> ASTNode:
        """Parse either a block or a single statement"""
        if self.check(TokenType.LEFT_BRACE):
            return self.parse_block()
        else:
            statement = self.parse_statement()
            if not statement:
                raise ParseError("Expected statement", self.peek())
            return statement
    
    def parse_expression_statement(self) -> ASTNode:
        """Parse expression statement (for function calls, etc.)"""
        expr = self.parse_expression()
        self.consume(TokenType.SEMICOLON, "Expected ';' after expression")
        return expr
    
    def parse_expression(self) -> ASTNode:
        """Parse expression - starts with lowest precedence"""
        return self.parse_logical_or()
    
    def parse_logical_or(self) -> ASTNode:
        """Parse logical OR (||)"""
        expr = self.parse_logical_and()
        
        while self.match(TokenType.OR):
            operator = self.previous().value
            right = self.parse_logical_and()
            position = create_position(self.previous().line, self.previous().column)
            expr = BinaryExpression(operator, expr, right, position)
        
        return expr
    
    def parse_logical_and(self) -> ASTNode:
        """Parse logical AND (&&)"""
        expr = self.parse_equality()
        
        while self.match(TokenType.AND):
            operator = self.previous().value
            right = self.parse_equality()
            position = create_position(self.previous().line, self.previous().column)
            expr = BinaryExpression(operator, expr, right, position)
        
        return expr
    
    def parse_equality(self) -> ASTNode:
        """Parse equality operators (==, !=)"""
        expr = self.parse_comparison()
        
        while self.match(TokenType.EQUAL, TokenType.NOT_EQUAL):
            operator = self.previous().value
            right = self.parse_comparison()
            position = create_position(self.previous().line, self.previous().column)
            expr = BinaryExpression(operator, expr, right, position)
        
        return expr
    
    def parse_comparison(self) -> ASTNode:
        """Parse comparison operators (<, >, <=, >=)"""
        expr = self.parse_addition()
        
        while self.match(TokenType.LESS, TokenType.GREATER, TokenType.LESS_EQUAL, TokenType.GREATER_EQUAL):
            operator = self.previous().value
            right = self.parse_addition()
            position = create_position(self.previous().line, self.previous().column)
            expr = BinaryExpression(operator, expr, right, position)
        
        return expr
    
    def parse_addition(self) -> ASTNode:
        """Parse addition and subtraction (+, -)"""
        expr = self.parse_multiplication()
        
        while self.match(TokenType.PLUS, TokenType.MINUS):
            operator = self.previous().value
            right = self.parse_multiplication()
            position = create_position(self.previous().line, self.previous().column)
            expr = BinaryExpression(operator, expr, right, position)
        
        return expr
    
    def parse_multiplication(self) -> ASTNode:
        """Parse multiplication, division, and modulo (*, /, %)"""
        expr = self.parse_unary()
        
        while self.match(TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            operator = self.previous().value
            right = self.parse_unary()
            position = create_position(self.previous().line, self.previous().column)
            expr = BinaryExpression(operator, expr, right, position)
        
        return expr
    
    def parse_unary(self) -> ASTNode:
        """Parse unary operators (!, -, +)"""
        if self.match(TokenType.NOT, TokenType.MINUS, TokenType.PLUS):
            operator = self.previous().value
            operand = self.parse_unary()
            position = create_position(self.previous().line, self.previous().column)
            return UnaryExpression(operator, operand, position)
        
        return self.parse_primary()
    
    def parse_primary(self) -> ASTNode:
        """Parse primary expressions (literals, identifiers, function calls)"""
        if self.match(TokenType.NUMBER):
            value = float(self.previous().value) if '.' in self.previous().value else int(self.previous().value)
            literal_type = DataType.FLOAT if isinstance(value, float) else DataType.INT
            position = create_position(self.previous().line, self.previous().column)
            return Literal(value, literal_type, position)
        
        if self.match(TokenType.STRING):
            value = self.previous().value[1:-1]  # Remove quotes
            position = create_position(self.previous().line, self.previous().column)
            return Literal(value, DataType.STRING, position)
        
        if self.match(TokenType.TRUE, TokenType.FALSE):
            value = self.previous().value == 'true'
            position = create_position(self.previous().line, self.previous().column)
            return Literal(value, DataType.BOOL, position)
        
        if self.match(TokenType.IDENTIFIER):
            name = self.previous().value
            position = create_position(self.previous().line, self.previous().column)
            
            # Check if this is a function call
            if self.check(TokenType.LEFT_PAREN):
                return self.parse_function_call(name, position)
            else:
                return Identifier(name, position)
        
        if self.match(TokenType.LEFT_PAREN):
            expr = self.parse_expression()
            self.consume(TokenType.RIGHT_PAREN, "Expected ')' after expression")
            return expr
        
        if self.match(TokenType.LEFT_BRACKET):
            return self.parse_array_literal()
        
        raise ParseError("Expected expression", self.peek())
    
    def parse_function_call(self, name: str, position: Position) -> FunctionCall:
        """Parse function call"""
        # Consume '('
        self.advance()  # Skip LEFT_PAREN
        
        # Parse arguments
        arguments = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                argument = self.parse_expression()
                arguments.append(argument)
                
                if not self.consume(TokenType.COMMA, None):
                    break
        
        # Consume ')'
        self.consume(TokenType.RIGHT_PAREN, "Expected ')' after function arguments")
        
        identifier = Identifier(name, position)
        return FunctionCall(identifier, arguments, position)
    
    def parse_array_literal(self) -> ArrayLiteral:
        """Parse array literal"""
        # Consume '['
        self.advance()  # Skip LEFT_BRACKET
        
        # Parse elements
        elements = []
        if not self.check(TokenType.RIGHT_BRACKET):
            while True:
                element = self.parse_expression()
                elements.append(element)
                
                if not self.consume(TokenType.COMMA, None):
                    break
        
        # Consume ']'
        self.consume(TokenType.RIGHT_BRACKET, "Expected ']' after array elements")
        
        position = create_position(self.previous().line, self.previous().column)
        return ArrayLiteral(elements, position=position)
    
    def parse_type(self) -> DataType:
        """Parse type annotation"""
        if not self.check(TokenType.IDENTIFIER):
            raise ParseError("Expected type name", self.peek())
        
        type_name = self.advance().value.upper()
        
        # Map common type names
        type_map = {
            'VOID': DataType.VOID,
            'INT': DataType.INT,
            'FLOAT': DataType.FLOAT,
            'STRING': DataType.STRING,
            'BOOL': DataType.BOOL,
            'BOOLEAN': DataType.BOOL,
        }
        
        return type_map.get(type_name, DataType.UNKNOWN)
    
    # Utility methods
    def match(self, *types: TokenType) -> bool:
        """Check if current token matches any of the given types"""
        for token_type in types:
            if self.check(token_type):
                self.advance()
                return True
        return False
    
    def check(self, token_type: TokenType) -> bool:
        """Check if current token is of the given type"""
        return not self.is_at_end() and self.peek().type == token_type
    
    def advance(self) -> Token:
        """Advance to next token and return the previous one"""
        if not self.is_at_end():
            self.current += 1
        return self.previous()
    
    def is_at_end(self) -> bool:
        """Check if we've reached the end of the token stream"""
        return (self.current >= len(self.tokens) or 
                self.peek().type == TokenType.EOF)
    
    def peek(self) -> Token:
        """Look at the current token without consuming it"""
        return self.tokens[self.current]
    
    def peek_next(self) -> Token:
        """Look at the next token without consuming"""
        if self.current + 1 < len(self.tokens):
            return self.tokens[self.current + 1]
        return self.tokens[-1]  # Return EOF token
    
    def previous(self) -> Token:
        """Get the previous token"""
        return self.tokens[self.current - 1]
    
    def consume(self, token_type: TokenType, message: Optional[str] = None) -> bool:
        """Consume a token if it matches, otherwise raise error"""
        if self.check(token_type):
            self.advance()
            return True
        
        if message:
            raise ParseError(message, self.peek())
        return False
    
    def synchronize(self) -> None:
        """Skip tokens until a statement boundary is found"""
        self.advance()
        safety_count = 0
        max_safety = 1000  # Prevent infinite loops
        
        while not self.is_at_end() and safety_count < max_safety:
            safety_count += 1
            if self.previous().type in {TokenType.SEMICOLON}:
                return
            
            if self.peek().type in {TokenType.MODULE, TokenType.FUNC, TokenType.LET, 
                                   TokenType.VAR, TokenType.IF, TokenType.WHILE, 
                                   TokenType.FOR, TokenType.RETURN}:
                return
            
            self.advance()
    
    def synchronize_to_delimiter(self) -> None:
        """Skip tokens until a delimiter is found"""
        self.advance()
        safety_count = 0
        max_safety = 1000  # Prevent infinite loops
        
        while not self.is_at_end() and safety_count < max_safety:
            safety_count += 1
            if self.peek().type in {TokenType.SEMICOLON, TokenType.RIGHT_BRACE, 
                                   TokenType.RIGHT_PAREN, TokenType.EOF}:
                return
            
            self.advance()


# Convenience function
def parse_source(source: str) -> Program:
    """Parse source code string into AST"""
    lexer = Lexer(source)
    parser = Parser(lexer)
    return parser.parse(source)


if __name__ == "__main__":
    # Test the parser
    test_source = """
    module test {
        func main() -> Void {
            let x = 42
            let message = "Hello, World!"
            if x > 0 {
                return message
            }
        }
    }
    """
    
    try:
        lexer = Lexer(test_source)
        parser = Parser(lexer)
        ast = parser.parse(test_source)
        
        print("Parsing successful!")
        print(f"Program has {len(ast.modules)} modules")
        
        for module in ast.modules:
            print(f"Module: {module.name}")
            for statement in module.statements:
                print(f"  Statement: {type(statement).__name__}")
        
    except Exception as e:
        print(f"Parsing failed: {e}")