"""
NexusLang Lexical Analyzer
Converts source code into tokens for parsing
"""

import re
from enum import Enum, auto
from typing import List, Tuple, Optional
from dataclasses import dataclass


class TokenType(Enum):
    # Literals
    NUMBER = auto()
    STRING = auto()
    BOOLEAN = auto()
    
    # Identifiers
    IDENTIFIER = auto()
    
    # Keywords
    MODULE = auto()
    FUNC = auto()
    LET = auto()
    VAR = auto()
    RETURN = auto()
    IF = auto()
    ELSE = auto()
    WHILE = auto()
    FOR = auto()
    IN = auto()
    TRUE = auto()
    FALSE = auto()
    NONE = auto()
    IMPORT = auto()
    
    # Operators
    ASSIGN = auto()           # =
    PLUS = auto()            # +
    MINUS = auto()           # -
    STAR = auto()            # *
    SLASH = auto()           # /
    PERCENT = auto()         # %
    EQUAL = auto()           # ==
    NOT_EQUAL = auto()       # !=
    LESS = auto()            # <
    GREATER = auto()         # >
    LESS_EQUAL = auto()      # <=
    GREATER_EQUAL = auto()   # >=
    AND = auto()             # &&
    OR = auto()              # ||
    NOT = auto()             # !
    
    # Delimiters
    LEFT_PAREN = auto()      # (
    RIGHT_PAREN = auto()     # )
    LEFT_BRACE = auto()      # {
    RIGHT_BRACE = auto()     # }
    LEFT_BRACKET = auto()    # [
    RIGHT_BRACKET = auto()   # ]
    COMMA = auto()           # ,
    DOT = auto()             # .
    SEMICOLON = auto()       # ;
    COLON = auto()           # :
    ARROW = auto()           # ->
    PIPE = auto()            # |
    
    # Special
    NEWLINE = auto()
    EOF = auto()
    ERROR = auto()
    COMMENT = auto()


@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    column: int
    
    def __str__(self) -> str:
        return f"Token({self.type.name}, '{self.value}', {self.line}, {self.column})"


class LexicalError(Exception):
    """Exception raised when lexical analysis fails"""
    def __init__(self, message: str, line: int, column: int):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"Lexical error at line {line}, column {column}: {message}")


class Lexer:
    """NexusLang Lexical Analyzer"""
    
    def __init__(self, source: str):
        self.source = source
        self.tokens: List[Token] = []
        self.position = 0
        self.line = 1
        self.column = 1
        
        # Define regex patterns
        self.patterns = [
            # Comments (skip)
            (r'//[^\n]*', TokenType.COMMENT),
            (r'/\*.*?\*/', TokenType.COMMENT, re.DOTALL),
            
            # Strings
            (r'"([^"\\]|\\.)*"', TokenType.STRING),
            
            # Numbers
            (r'\d+\.\d+', TokenType.NUMBER),  # Float
            (r'\d+', TokenType.NUMBER),       # Integer
            
            # Multi-character operators (before single character)
            (r'==', TokenType.EQUAL),
            (r'!=', TokenType.NOT_EQUAL),
            (r'<=', TokenType.LESS_EQUAL),
            (r'>=', TokenType.GREATER_EQUAL),
            (r'&&', TokenType.AND),
            (r'\|\|', TokenType.OR),
            (r'->', TokenType.ARROW),
            
            # Braces (specific handling for { and })
            (r'\{', TokenType.LEFT_BRACE),
            (r'\}', TokenType.RIGHT_BRACE),
            
            # Assignment operator (specific handling for =)
            (r'=', TokenType.ASSIGN),
            
            # Delimiters (note: {} are handled separately)
            (r'[()\[\].,;:]', None),  # Skip individual delimiters
            
            # Single character operators (note: = is handled by operator mapping)
            (r'[+\-*/%<>!]', None),  # Skip individual operators
            
            # Identifiers and Keywords (resolves keywords later)
            (r'[a-zA-Z_][a-zA-Z0-9_]*', TokenType.IDENTIFIER),
            
            # Whitespace (skip)
            (r'\s+', None),
        ]
    
    def tokenize(self) -> List[Token]:
        """Tokenize the entire source code"""
        self.tokens = []
        self.position = 0
        self.line = 1
        self.column = 1
        
        while self.position < len(self.source):
            try:
                self._scan_token()
            except LexicalError as e:
                # Store error token and continue
                error_token = Token(TokenType.ERROR, e.message, e.line, e.column)
                self.tokens.append(error_token)
                # Skip the problematic character
                self.position += 1
                self.column += 1
        
        # Add EOF token
        self.tokens.append(Token(TokenType.EOF, "", self.line, self.column))
        return self.tokens
    
    def _scan_token(self) -> None:
        """Scan and add a single token"""
        # Try each pattern
        for pattern_info in self.patterns:
            if len(pattern_info) == 2:
                pattern, token_type = pattern_info
                flags = 0
            else:
                pattern, token_type, flags = pattern_info
            
            match = re.match(pattern, self.source[self.position:], flags)
            if match:
                value = match.group(0)
                
                # Skip whitespace, comments, operators, and delimiters
                if token_type is None:
                    self._update_position(value)
                    return
                
                # Resolve keywords, operators, and delimiters
                if value in self._keyword_map:
                    token_type = self._keyword_map[value]
                elif value in self._operator_map:
                    token_type = self._operator_map[value]
                elif value in self._delimiter_map:
                    token_type = self._delimiter_map[value]
                
                # Special handling for line numbers
                if value == '\n':
                    self.line += 1
                    self.column = 1
                else:
                    self.column += len(value)
                
                self.position += len(value)
                self.tokens.append(Token(token_type, value, self.line, self.column - len(value)))
                return
        
        # No pattern matched - invalid character
        char = self.source[self.position]
        raise LexicalError(f"Invalid character: '{char}'", self.line, self.column)
    
    def _update_position(self, text: str) -> None:
        """Update line and column position"""
        lines = text.split('\n')
        if len(lines) > 1:
            self.line += len(lines) - 1
            self.column = len(lines[-1]) + 1
        else:
            self.column += len(text)
        self.position += len(text)
    
    @property
    def _keyword_map(self) -> dict:
        return {
            'module': TokenType.MODULE,
            'func': TokenType.FUNC,
            'let': TokenType.LET,
            'var': TokenType.VAR,
            'return': TokenType.RETURN,
            'if': TokenType.IF,
            'else': TokenType.ELSE,
            'while': TokenType.WHILE,
            'for': TokenType.FOR,
            'in': TokenType.IN,
            'true': TokenType.TRUE,
            'false': TokenType.FALSE,
            'none': TokenType.NONE,
            'import': TokenType.IMPORT,
        }
    
    @property
    def _operator_map(self) -> dict:
        return {
            '=': TokenType.ASSIGN,
            '+': TokenType.PLUS,
            '-': TokenType.MINUS,
            '*': TokenType.STAR,
            '/': TokenType.SLASH,
            '%': TokenType.PERCENT,
            '==': TokenType.EQUAL,
            '!=': TokenType.NOT_EQUAL,
            '<': TokenType.LESS,
            '>': TokenType.GREATER,
            '<=': TokenType.LESS_EQUAL,
            '>=': TokenType.GREATER_EQUAL,
            '&&': TokenType.AND,
            '||': TokenType.OR,
            '!': TokenType.NOT,
            '->': TokenType.ARROW,
            '|': TokenType.PIPE,
        }
    
    @property
    def _delimiter_map(self) -> dict:
        return {
            '(': TokenType.LEFT_PAREN,
            ')': TokenType.RIGHT_PAREN,
            '{': TokenType.LEFT_BRACE,
            '}': TokenType.RIGHT_BRACE,
            '[': TokenType.LEFT_BRACKET,
            ']': TokenType.RIGHT_BRACKET,
            ',': TokenType.COMMA,
            '.': TokenType.DOT,
            ';': TokenType.SEMICOLON,
            ':': TokenType.COLON,
        }
    
    def get_token_stream(self) -> List[Token]:
        """Get the current token stream"""
        return self.tokens
    
    def reset(self) -> None:
        """Reset the lexer for reuse"""
        self.tokens = []
        self.position = 0
        self.line = 1
        self.column = 1


# Utility functions
def tokenize_source(source: str) -> List[Token]:
    """Convenience function to tokenize source code"""
    lexer = Lexer(source)
    return lexer.tokenize()


def print_tokens(tokens: List[Token]) -> None:
    """Print tokens in a readable format"""
    for token in tokens:
        print(f"{token.line:3d}:{token.column:3d} {token.type.name:15s} '{token.value}'")


# Error recovery strategies
class ErrorRecovery:
    """Error recovery strategies for lexical analysis"""
    
    @staticmethod
    def skip_to_delimiter(tokens: List[Token], start_idx: int) -> int:
        """Skip tokens until a statement delimiter is found"""
        delimiter_tokens = {TokenType.SEMICOLON, TokenType.RIGHT_BRACE, TokenType.EOF}
        
        for i in range(start_idx, len(tokens)):
            if tokens[i].type in delimiter_tokens:
                return i + 1
        
        return len(tokens)
    
    @staticmethod
    def insert_missing_token(tokens: List[Token], missing_type: TokenType, 
                           line: int, column: int) -> None:
        """Insert a missing token to help with error recovery"""
        missing_token = Token(missing_type, "", line, column)
        tokens.append(missing_token)


if __name__ == "__main__":
    # Test the lexer
    test_source = """
    module hello {
        func main() -> Void {
            let x = 42
            let message = "Hello, World!"
            return message
        }
    }
    """
    
    tokens = tokenize_source(test_source)
    print_tokens(tokens)