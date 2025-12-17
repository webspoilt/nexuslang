"""
NexusLang Semantic Analysis and Error Prevention System
Analyzes code for semantic errors, performance issues, and provides preventive recommendations
"""

from typing import List, Dict, Optional, Tuple, Set, Any
from dataclasses import dataclass
from enum import Enum
import re
import ast


class ErrorType(Enum):
    """Types of semantic errors"""
    TYPE_MISMATCH = "type_mismatch"
    UNDEFINED_VARIABLE = "undefined_variable"
    UNDEFINED_FUNCTION = "undefined_function"
    SCOPE_ERROR = "scope_error"
    DIVISION_BY_ZERO = "division_by_zero"
    NULL_REFERENCE = "null_reference"
    INFINITE_LOOP = "infinite_loop"
    MEMORY_LEAK = "memory_leak"
    PERFORMANCE_ISSUE = "performance_issue"
    LOGIC_ERROR = "logic_error"
    STYLE_VIOLATION = "style_violation"


class SeverityLevel(Enum):
    """Severity levels for errors and warnings"""
    CRITICAL = "critical"
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"
    SUGGESTION = "suggestion"


@dataclass
class SemanticError:
    """Represents a semantic error found in code"""
    error_type: ErrorType
    severity: SeverityLevel
    message: str
    line_number: int
    column: int
    suggested_fix: str
    affected_variables: List[str] = None
    code_snippet: str = ""


@dataclass
class CodeAnalysis:
    """Comprehensive code analysis results"""
    errors: List[SemanticError]
    warnings: List[SemanticError]
    suggestions: List[SemanticError]
    metrics: Dict[str, float]
    complexity_analysis: Dict[str, Any]
    performance_analysis: Dict[str, Any]
    security_analysis: Dict[str, Any]


class SemanticAnalyzer:
    """Semantic analyzer for NexusLang code"""
    
    def __init__(self):
        self.built_in_functions = self._initialize_built_in_functions()
        self.built_in_types = self._initialize_built_in_types()
        self.error_patterns = self._initialize_error_patterns()
        self.performance_patterns = self._initialize_performance_patterns()
        self.security_patterns = self._initialize_security_patterns()
        self.style_rules = self._initialize_style_rules()
    
    def analyze_code(self, code: str, context: Optional[Dict] = None) -> CodeAnalysis:
        """Perform comprehensive semantic analysis of code"""
        errors = []
        warnings = []
        suggestions = []
        
        # Basic syntax parsing
        try:
            ast_tree = self._parse_code(code)
        except Exception as e:
            errors.append(SemanticError(
                error_type=ErrorType.LOGIC_ERROR,
                severity=SeverityLevel.CRITICAL,
                message=f"Syntax error: {str(e)}",
                line_number=1,
                column=1,
                suggested_fix="Check syntax and parentheses/braces matching"
            ))
            return CodeAnalysis(errors, warnings, suggestions, {}, {}, {}, {})
        
        # Variable scope analysis
        errors.extend(self._analyze_variable_scope(ast_tree, code))
        
        # Type analysis
        errors.extend(self._analyze_types(ast_tree, code))
        
        # Function analysis
        errors.extend(self._analyze_functions(ast_tree, code))
        
        # Performance analysis
        warnings.extend(self._analyze_performance(ast_tree, code))
        
        # Security analysis
        warnings.extend(self._analyze_security(ast_tree, code))
        
        # Style analysis
        suggestions.extend(self._analyze_style(ast_tree, code))
        
        # Calculate metrics
        metrics = self._calculate_metrics(ast_tree, code)
        complexity_analysis = self._analyze_complexity(ast_tree)
        performance_analysis = self._analyze_performance_metrics(ast_tree)
        security_analysis = self._analyze_security_metrics(ast_tree)
        
        return CodeAnalysis(
            errors=errors,
            warnings=warnings,
            suggestions=suggestions,
            metrics=metrics,
            complexity_analysis=complexity_analysis,
            performance_analysis=performance_analysis,
            security_analysis=security_analysis
        )
    
    def check_runtime_safety(self, code: str, inputs: Dict[str, Any] = None) -> List[SemanticError]:
        """Check for runtime safety issues"""
        errors = []
        
        # Check for potential null references
        if "null" in code.lower() or "none" in code.lower():
            errors.append(SemanticError(
                error_type=ErrorType.NULL_REFERENCE,
                severity=SeverityLevel.WARNING,
                message="Potential null reference detected",
                line_number=1,
                column=1,
                suggested_fix="Use null-safe operations or add null checks"
            ))
        
        # Check for division operations
        division_matches = re.finditer(r'(\w+)\s*/\s*(\w+)', code)
        for match in division_matches:
            left_var, right_var = match.groups()
            if inputs and right_var in inputs and inputs[right_var] == 0:
                errors.append(SemanticError(
                    error_type=ErrorType.DIVISION_BY_ZERO,
                    severity=SeverityLevel.ERROR,
                    message=f"Division by zero: {left_var} / {right_var}",
                    line_number=1,
                    column=match.start(),
                    suggested_fix="Add zero check before division"
                ))
        
        return errors
    
    def suggest_optimizations(self, code: str) -> List[str]:
        """Suggest performance optimizations"""
        suggestions = []
        
        # Check for inefficient patterns
        if "for" in code and "len" in code:
            suggestions.append(
                "Consider using 'for item in collection' instead of indexing for better performance"
            )
        
        if code.count("if") > 5:
            suggestions.append(
                "Multiple if-else chains detected. Consider using a switch statement or lookup table"
            )
        
        if "while" in code and "i++" in code:
            suggestions.append(
                "Check while loop for potential infinite loop conditions"
            )
        
        if len(code) > 1000:
            suggestions.append(
                "Large function detected. Consider breaking into smaller functions"
            )
        
        return suggestions
    
    def _parse_code(self, code: str):
        """Parse code into AST for analysis"""
        # Simple parsing - in a real implementation, this would use the actual NexusLang parser
        # For now, we'll create a basic AST representation
        lines = code.split('\n')
        return {
            'type': 'program',
            'body': [{'type': 'statement', 'content': line, 'line': i+1} for i, line in enumerate(lines) if line.strip()]
        }
    
    def _analyze_variable_scope(self, ast_tree, code: str) -> List[SemanticError]:
        """Analyze variable scope and usage"""
        errors = []
        
        # Simple scope analysis - check for undefined variables
        lines = code.split('\n')
        defined_vars = set()
        used_vars = set()
        
        for i, line in enumerate(lines):
            # Check for variable definitions
            let_match = re.search(r'\blet\s+(\w+)', line)
            if let_match:
                defined_vars.add(let_match.group(1))
            
            # Check for variable usage (simplified)
            var_matches = re.findall(r'\b(\w+)\b', line)
            for var in var_matches:
                if var not in ['let', 'var', 'func', 'if', 'else', 'while', 'for', 'return', 'true', 'false']:
                    used_vars.add(var)
        
        # Find undefined variables
        undefined_vars = used_vars - defined_vars
        for var in undefined_vars:
            errors.append(SemanticError(
                error_type=ErrorType.UNDEFINED_VARIABLE,
                severity=SeverityLevel.ERROR,
                message=f"Undefined variable: {var}",
                line_number=1,
                column=1,
                suggested_fix=f"Define {var} before using it or check for typos"
            ))
        
        return errors
    
    def _analyze_types(self, ast_tree, code: str) -> List[SemanticError]:
        """Analyze type compatibility and usage"""
        errors = []
        
        # Check for type mismatches in operations
        if "+" in code and '"' in code:
            # String concatenation with potential type mismatch
            errors.append(SemanticError(
                error_type=ErrorType.TYPE_MISMATCH,
                severity=SeverityLevel.WARNING,
                message="Potential type mismatch in addition operation",
                line_number=1,
                column=1,
                suggested_fix="Ensure both operands are the same type or use explicit conversion"
            ))
        
        # Check for boolean operations on non-boolean values
        if re.search(r'&&|\|\||!', code):
            errors.append(SemanticError(
                error_type=ErrorType.TYPE_MISMATCH,
                severity=SeverityLevel.WARNING,
                message="Boolean operations detected - ensure operands are boolean",
                line_number=1,
                column=1,
                suggested_fix="Use explicit boolean conversion if needed"
            ))
        
        return errors
    
    def _analyze_functions(self, ast_tree, code: str) -> List[SemanticError]:
        """Analyze function definitions and calls"""
        errors = []
        
        # Check for function definitions
        func_defs = re.findall(r'\bfunc\s+(\w+)', code)
        
        # Check for function calls
        func_calls = re.findall(r'\b(\w+)\s*\(', code)
        
        # Find undefined function calls
        for call in func_calls:
            if call not in func_defs and call not in self.built_in_functions:
                errors.append(SemanticError(
                    error_type=ErrorType.UNDEFINED_FUNCTION,
                    severity=SeverityLevel.ERROR,
                    message=f"Undefined function: {call}",
                    line_number=1,
                    column=1,
                    suggested_fix=f"Define function {call} or check for typos"
                ))
        
        return errors
    
    def _analyze_performance(self, ast_tree, code: str) -> List[SemanticError]:
        """Analyze potential performance issues"""
        warnings = []
        
        # Check for inefficient loops
        if "for" in code and "while" in code:
            warnings.append(SemanticError(
                error_type=ErrorType.PERFORMANCE_ISSUE,
                severity=SeverityLevel.WARNING,
                message="Multiple loop types detected - ensure appropriate loop choice",
                line_number=1,
                column=1,
                suggested_fix="Use 'for' for iterations, 'while' for conditions"
            ))
        
        # Check for complex conditions
        condition_complexity = code.count("&&") + code.count("||")
        if condition_complexity > 3:
            warnings.append(SemanticError(
                error_type=ErrorType.PERFORMANCE_ISSUE,
                severity=SeverityLevel.WARNING,
                message="Complex boolean conditions may impact performance",
                line_number=1,
                column=1,
                suggested_fix="Consider breaking complex conditions into simpler parts"
            ))
        
        return warnings
    
    def _analyze_security(self, ast_tree, code: str) -> List[SemanticError]:
        """Analyze potential security issues"""
        warnings = []
        
        # Check for hardcoded values that might be sensitive
        string_literals = re.findall(r'"([^"]*)"', code)
        for literal in string_literals:
            if any(keyword in literal.lower() for keyword in ['password', 'key', 'secret', 'token']):
                warnings.append(SemanticError(
                    error_type=ErrorType.LOGIC_ERROR,
                    severity=SeverityLevel.WARNING,
                    message=f"Potential hardcoded sensitive data: {literal[:20]}...",
                    line_number=1,
                    column=1,
                    suggested_fix="Use environment variables or secure configuration for sensitive data"
                ))
        
        return warnings
    
    def _analyze_style(self, ast_tree, code: str) -> List[SemanticError]:
        """Analyze code style and conventions"""
        suggestions = []
        
        lines = code.split('\n')
        
        for i, line in enumerate(lines):
            if line.strip():
                # Check for missing semicolons
                if not line.strip().endswith((';', '{', '}', '//')) and not any(keyword in line for keyword in ['if', 'else', 'while', 'for', 'func']):
                    if len(line.strip()) > 5:  # Avoid flagging empty/minimal lines
                        suggestions.append(SemanticError(
                            error_type=ErrorType.STYLE_VIOLATION,
                            severity=SeverityLevel.SUGGESTION,
                            message="Missing semicolon or statement terminator",
                            line_number=i + 1,
                            column=1,
                            suggested_fix="Add semicolon or check statement syntax"
                        ))
        
        return suggestions
    
    def _calculate_metrics(self, ast_tree, code: str) -> Dict[str, float]:
        """Calculate code quality metrics"""
        lines = code.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        
        # Basic metrics
        total_lines = len(lines)
        code_lines = len(non_empty_lines)
        comment_lines = len([line for line in lines if line.strip().startswith('//')])
        
        # Complexity metrics
        brace_count = code.count('{') + code.count('}')
        function_count = len(re.findall(r'\bfunc\s+\w+', code))
        variable_count = len(re.findall(r'\blet\s+\w+', code))
        
        return {
            'lines_of_code': code_lines,
            'total_lines': total_lines,
            'comment_ratio': comment_lines / max(code_lines, 1),
            'function_count': function_count,
            'variable_count': variable_count,
            'brace_balance': abs(code.count('{') - code.count('}')),
            'complexity_score': min(brace_count / max(code_lines, 1), 1.0)
        }
    
    def _analyze_complexity(self, ast_tree) -> Dict[str, Any]:
        """Analyze code complexity"""
        return {
            'cyclomatic_complexity': 1,  # Simplified
            'nesting_level': 1,  # Simplified
            'maintainability_index': 0.8  # Simplified
        }
    
    def _analyze_performance_metrics(self, ast_tree) -> Dict[str, Any]:
        """Analyze performance characteristics"""
        return {
            'algorithm_complexity': 'O(n)',  # Simplified
            'memory_usage': 'low',  # Simplified
            'optimization_potential': 'medium'  # Simplified
        }
    
    def _analyze_security_metrics(self, ast_tree) -> Dict[str, Any]:
        """Analyze security characteristics"""
        return {
            'security_score': 0.8,  # Simplified
            'vulnerabilities': [],
            'recommendations': [
                "Validate all inputs",
                "Use secure coding practices",
                "Avoid hardcoded credentials"
            ]
        }
    
    def _initialize_built_in_functions(self) -> Set[str]:
        """Initialize list of built-in functions"""
        return {
            'print', 'len', 'range', 'map', 'filter', 'reduce',
            'abs', 'min', 'max', 'sum', 'sorted'
        }
    
    def _initialize_built_in_types(self) -> Set[str]:
        """Initialize list of built-in types"""
        return {
            'Int', 'Float', 'String', 'Bool', 'Void',
            'Array', 'Dictionary', 'Optional'
        }
    
    def _initialize_error_patterns(self) -> List[Dict]:
        """Initialize error detection patterns"""
        return [
            {
                'pattern': r'\b\d+\s*/\s*0\b',
                'error_type': ErrorType.DIVISION_BY_ZERO,
                'severity': SeverityLevel.CRITICAL
            },
            {
                'pattern': r'\bnull\b|\bnone\b',
                'error_type': ErrorType.NULL_REFERENCE,
                'severity': SeverityLevel.WARNING
            }
        ]
    
    def _initialize_performance_patterns(self) -> List[Dict]:
        """Initialize performance issue patterns"""
        return [
            {
                'pattern': r'for\s+\w+\s+in\s+range\(len\(',
                'issue': 'inefficient_loop',
                'severity': SeverityLevel.WARNING
            }
        ]
    
    def _initialize_security_patterns(self) -> List[Dict]:
        """Initialize security issue patterns"""
        return [
            {
                'pattern': r'(password|secret|key|token)\s*=\s*["\'][^"\']*["\']',
                'issue': 'hardcoded_credential',
                'severity': SeverityLevel.ERROR
            }
        ]
    
    def _initialize_style_rules(self) -> List[Dict]:
        """Initialize code style rules"""
        return [
            {
                'rule': 'camelCase_variables',
                'pattern': r'\b[a-z]+[A-Z]',
                'severity': SeverityLevel.SUGGESTION
            },
            {
                'rule': 'function_names_lowercase',
                'pattern': r'\bfunc\s+[A-Z]',
                'severity': SeverityLevel.SUGGESTION
            }
        ]


# Convenience functions
def analyze_code_semantically(code: str) -> CodeAnalysis:
    """Perform semantic analysis on code"""
    analyzer = SemanticAnalyzer()
    return analyzer.analyze_code(code)


def check_code_safety(code: str, inputs: Dict[str, Any] = None) -> List[SemanticError]:
    """Check code for runtime safety issues"""
    analyzer = SemanticAnalyzer()
    return analyzer.check_runtime_safety(code, inputs)


def get_optimization_suggestions(code: str) -> List[str]:
    """Get performance optimization suggestions"""
    analyzer = SemanticAnalyzer()
    return analyzer.suggest_optimizations(code)


def demo_semantic_analysis():
    """Demonstrate semantic analysis capabilities"""
    print("=== SEMANTIC ANALYSIS DEMO ===\n")
    
    analyzer = SemanticAnalyzer()
    
    # Test code with various issues
    test_code = '''
let userPassword = "secret123"
let result = x / 0
func calculate(x: Int, y: Int) {
    return x + y
}
undefinedFunction()
if condition && otherCondition && thirdCondition {
    doSomething()
}
'''
    
    print("Test Code:")
    print(test_code)
    print("\n" + "-"*50)
    
    # Perform analysis
    analysis = analyzer.analyze_code(test_code)
    
    print(f"\nAnalysis Results:")
    print(f"Errors: {len(analysis.errors)}")
    for error in analysis.errors:
        print(f"  - {error.severity.value}: {error.message}")
    
    print(f"\nWarnings: {len(analysis.warnings)}")
    for warning in analysis.warnings:
        print(f"  - {warning.severity.value}: {warning.message}")
    
    print(f"\nSuggestions: {len(analysis.suggestions)}")
    for suggestion in analysis.suggestions:
        print(f"  - {suggestion.severity.value}: {suggestion.message}")
    
    print(f"\nMetrics:")
    for metric, value in analysis.metrics.items():
        print(f"  - {metric}: {value}")
    
    print("\n" + "="*50)


if __name__ == "__main__":
    demo_semantic_analysis()