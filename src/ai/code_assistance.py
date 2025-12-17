"""
NexusLang AI-Assisted Code Completion and Documentation System
Provides intelligent code completion, documentation generation, and design pattern suggestions
"""

from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import re


class CompletionType(Enum):
    """Types of code completions"""
    KEYWORD = "keyword"
    VARIABLE = "variable"
    FUNCTION = "function"
    TYPE = "type"
    MODULE = "module"
    SNIPPET = "snippet"
    PATTERN = "pattern"


class DesignPattern(Enum):
    """Software design patterns"""
    SINGLETON = "singleton"
    FACTORY = "factory"
    OBSERVER = "observer"
    DECORATOR = "decorator"
    STRATEGY = "strategy"
    ADAPTER = "adapter"
    FACADE = "facade"
    ITERATOR = "iterator"
    COMMAND = "command"
    STATE = "state"


@dataclass
class CompletionSuggestion:
    """Represents a code completion suggestion"""
    text: str
    type: CompletionType
    description: str
    confidence: float
    example: Optional[str] = None


@dataclass
class CodeTemplate:
    """Represents a code template/snippet"""
    name: str
    description: str
    template: str
    parameters: List[str]
    usage: str
    examples: List[str]


class CodeCompletionEngine:
    """AI-powered code completion engine for NexusLang"""
    
    def __init__(self):
        self.keywords = self._initialize_keywords()
        self.code_templates = self._initialize_code_templates()
        self.completion_database = self._initialize_completion_database()
        self.domain_patterns = self._initialize_domain_patterns()
    
    def get_completions(self, 
                       partial_code: str, 
                       position: int, 
                       context: Optional[Dict] = None) -> List[CompletionSuggestion]:
        """Get code completions for given partial code and position"""
        completions = []
        
        # Extract context before the cursor
        before_cursor = partial_code[:position]
        after_cursor = partial_code[position:]
        
        # Get completions based on context
        completions.extend(self._get_keyword_completions(before_cursor))
        completions.extend(self._get_template_completions(before_cursor))
        completions.extend(self._get_pattern_completions(before_cursor, context))
        
        # Sort by confidence
        completions.sort(key=lambda x: x.confidence, reverse=True)
        
        return completions[:10]  # Return top 10 suggestions
    
    def generate_documentation(self, code: str, element_type: str = "function") -> str:
        """Generate documentation for code elements"""
        if element_type == "function":
            return self._generate_function_documentation(code)
        elif element_type == "variable":
            return self._generate_variable_documentation(code)
        elif element_type == "class":
            return self._generate_class_documentation(code)
        else:
            return self._generate_general_documentation(code)
    
    def suggest_design_patterns(self, 
                               code_context: str, 
                               requirements: List[str]) -> List[Dict]:
        """Suggest appropriate design patterns based on context and requirements"""
        suggestions = []
        
        for pattern in DesignPattern:
            score = self._calculate_pattern_relevance(pattern, code_context, requirements)
            if score > 0.3:
                pattern_info = {
                    "pattern": pattern.value,
                    "description": self._get_pattern_description(pattern),
                    "relevance_score": score,
                    "implementation": self._get_pattern_implementation(pattern),
                    "example": self._get_pattern_example(pattern)
                }
                suggestions.append(pattern_info)
        
        # Sort by relevance score
        suggestions.sort(key=lambda x: x["relevance_score"], reverse=True)
        return suggestions
    
    def _get_keyword_completions(self, before_cursor: str) -> List[CompletionSuggestion]:
        """Get keyword completions based on current context"""
        completions = []
        
        # Common patterns that suggest keywords
        if before_cursor.endswith(" "):
            suggestions = ["let", "var", "func", "if", "else", "while", "for", "return"]
        elif before_cursor.endswith("le"):
            suggestions = ["let"]
        elif before_cursor.endswith("fu"):
            suggestions = ["func"]
        elif before_cursor.endswith("i"):
            suggestions = ["if"]
        else:
            suggestions = []
        
        for keyword in suggestions:
            completions.append(CompletionSuggestion(
                text=keyword,
                type=CompletionType.KEYWORD,
                description=f"Keyword: {keyword}",
                confidence=0.8,
                example=f"{keyword} example"
            ))
        
        return completions
    
    def _get_template_completions(self, before_cursor: str) -> List[CompletionSuggestion]:
        """Get template completions based on current context"""
        completions = []
        
        # Look for specific patterns that suggest templates
        if "create" in before_cursor.lower():
            completions.append(CompletionSuggestion(
                text="let ${1:name}: ${2:Type} = ${3:value};",
                type=CompletionType.SNIPPET,
                description="Variable declaration template",
                confidence=0.7,
                example="let x: Int = 42;"
            ))
        
        if "function" in before_cursor.lower():
            completions.append(CompletionSuggestion(
                text="func ${1:name}(${2:params}) -> ${3:Type} {\n    ${4:// Function body}\n    return ${5:value}\n}",
                type=CompletionType.SNIPPET,
                description="Function declaration template",
                confidence=0.7,
                example="func add(a, b) -> Int { return a + b }"
            ))
        
        if "loop" in before_cursor.lower():
            completions.append(CompletionSuggestion(
                text="for ${1:item} in ${2:collection} {\n    ${3:// Loop body}\n}",
                type=CompletionType.SNIPPET,
                description="For loop template",
                confidence=0.6,
                example="for item in items { print(item) }"
            ))
        
        return completions
    
    def _get_pattern_completions(self, 
                                before_cursor: str, 
                                context: Optional[Dict] = None) -> List[CompletionSuggestion]:
        """Get design pattern completions"""
        completions = []
        
        if not context:
            context = {}
        
        # AI/ML patterns
        if any(keyword in before_cursor.lower() for keyword in ["model", "ai", "neural", "train"]):
            completions.append(CompletionSuggestion(
                text="let model = createNeuralNetwork(config);",
                type=CompletionType.PATTERN,
                description="Neural network pattern",
                confidence=0.8,
                example="let classifier = createNeuralNetwork(config);"
            ))
        
        # Observer pattern
        if "event" in before_cursor.lower() or "notify" in before_cursor.lower():
            completions.append(CompletionSuggestion(
                text="// Observer pattern implementation\ninterface Observer {\n    update(event: Event)\n}\n\nclass Subject {\n    observers: Observer[] = []\n    \n    addObserver(observer: Observer) {\n        this.observers.push(observer)\n    }\n    \n    notify(event: Event) {\n        for (let observer of this.observers) {\n            observer.update(event)\n        }\n    }\n}",
                type=CompletionType.PATTERN,
                description="Observer pattern for event handling",
                confidence=0.7
            ))
        
        return completions
    
    def _generate_function_documentation(self, code: str) -> str:
        """Generate documentation for a function"""
        # Parse function signature
        func_match = re.search(r'func\s+(\w+)\s*\(([^)]*)\)\s*->\s*(\w+)', code)
        
        if func_match:
            func_name = func_match.group(1)
            params = func_match.group(2)
            return_type = func_match.group(3)
            
            doc = f"""/**
 * {func_name.capitalize()} function
 * 
 * @description Executes the {func_name} operation
 * @param params The function parameters
 * @returns {return_type} The result of the {func_name} operation
 * @example {self._generate_function_example(func_name, params, return_type)}
 */"""
            return doc
        else:
            return "// Unable to generate function documentation - please check syntax"
    
    def _generate_variable_documentation(self, code: str) -> str:
        """Generate documentation for a variable"""
        # Parse variable declaration
        var_match = re.search(r'(let|var)\s+(\w+)\s*(?::\s*(\w+))?\s*=\s*(.+)', code)
        
        if var_match:
            var_type = var_match.group(1)
            var_name = var_match.group(2)
            var_type_annotation = var_match.group(3) or "inferred"
            var_value = var_match.group(4)
            
            return f"""/**
 * {var_name} - {var_type} variable
 * 
 * @description Stores {var_value}
 * @type {var_type_annotation}
 * @value {var_value}
 */"""
        else:
            return "// Unable to generate variable documentation"
    
    def _generate_class_documentation(self, code: str) -> str:
        """Generate documentation for a class/module"""
        return """/**
 * Class/Module Documentation
 * 
 * @description Brief description of the class purpose
 * @author NexusLang AI
 * @version 1.0
 */"""
    
    def _generate_general_documentation(self, code: str) -> str:
        """Generate general documentation"""
        return """/**
 * Code Element Documentation
 * 
 * @description Auto-generated documentation
 * @note This is an AI-generated comment. Please review and modify as needed.
 */"""
    
    def _generate_function_example(self, func_name: str, params: str, return_type: str) -> str:
        """Generate example usage for a function"""
        if not params.strip():
            return f"{func_name}()"
        else:
            # Simple parameter parsing
            param_names = [p.strip().split(':')[0].strip() for p in params.split(',') if p.strip()]
            example_params = ', '.join([f'value{i+1}' for i in range(len(param_names))])
            return f"{func_name}({example_params})"
    
    def _calculate_pattern_relevance(self, 
                                   pattern: DesignPattern, 
                                   code_context: str, 
                                   requirements: List[str]) -> float:
        """Calculate relevance score for a design pattern"""
        relevance = 0.0
        
        # Base relevance based on pattern type and context
        pattern_keywords = {
            DesignPattern.SINGLETON: ["single", "instance", "unique"],
            DesignPattern.FACTORY: ["create", "build", "construct", "factory"],
            DesignPattern.OBSERVER: ["event", "notify", "listen", "observe"],
            DesignPattern.DECORATOR: ["extend", "enhance", "wrap", "decorate"],
            DesignPattern.STRATEGY: ["algorithm", "strategy", "behavior", "approach"],
            DesignPattern.ADAPTER: ["adapt", "convert", "interface", "legacy"],
            DesignPattern.FACADE: ["simplify", "interface", "complex", "facade"],
            DesignPattern.ITERATOR: ["iterate", "loop", "collection", "traverse"],
            DesignPattern.COMMAND: ["command", "action", "execute", "request"],
            DesignPattern.STATE: ["state", "behavior", "mode", "context"]
        }
        
        context_lower = code_context.lower()
        for keyword in pattern_keywords.get(pattern, []):
            if keyword in context_lower:
                relevance += 0.1
        
        # Check requirements for pattern match
        for req in requirements:
            req_lower = req.lower()
            if any(keyword in req_lower for keyword in pattern_keywords.get(pattern, [])):
                relevance += 0.2
        
        return min(relevance, 1.0)
    
    def _get_pattern_description(self, pattern: DesignPattern) -> str:
        """Get description of a design pattern"""
        descriptions = {
            DesignPattern.SINGLETON: "Ensures a class has only one instance",
            DesignPattern.FACTORY: "Creates objects without specifying exact classes",
            DesignPattern.OBSERVER: "Defines a subscription mechanism for objects",
            DesignPattern.DECORATOR: "Attaches additional responsibilities to objects",
            DesignPattern.STRATEGY: "Defines a family of algorithms and makes them interchangeable",
            DesignPattern.ADAPTER: "Allows incompatible interfaces to work together",
            DesignPattern.FACADE: "Provides a simplified interface to a complex subsystem",
            DesignPattern.ITERATOR: "Provides a way to access elements sequentially",
            DesignPattern.COMMAND: "Encapsulates requests as objects",
            DesignPattern.STATE: "Allows an object to change behavior when its internal state changes"
        }
        return descriptions.get(pattern, "Design pattern description not available")
    
    def _get_pattern_implementation(self, pattern: DesignPattern) -> str:
        """Get implementation template for a design pattern"""
        implementations = {
            DesignPattern.SINGLETON: """// Singleton Pattern
class Singleton {
    private static instance: Singleton
    
    private constructor() {}
    
    static getInstance(): Singleton {
        if (!this.instance) {
            this.instance = new Singleton()
        }
        return this.instance
    }
}""",
            DesignPattern.FACTORY: """// Factory Pattern
interface Product {
    method(): void
}

class ProductA implements Product {
    method(): void {
        // Product A implementation
    }
}

class ProductB implements Product {
    method(): void {
        // Product B implementation
    }
}

class Factory {
    static createProduct(type: string): Product {
        switch (type) {
            case 'A': return new ProductA()
            case 'B': return new ProductB()
            default: throw new Error('Unknown type')
        }
    }
}""",
            DesignPattern.OBSERVER: """// Observer Pattern
interface Observer {
    update(event: Event): void
}

class Subject {
    private observers: Observer[] = []
    
    addObserver(observer: Observer): void {
        this.observers.push(observer)
    }
    
    removeObserver(observer: Observer): void {
        const index = this.observers.indexOf(observer)
        if (index > -1) {
            this.observers.splice(index, 1)
        }
    }
    
    notify(event: Event): void {
        this.observers.forEach(observer => observer.update(event))
    }
}"""
        }
        return implementations.get(pattern, "// Pattern implementation not available")
    
    def _get_pattern_example(self, pattern: DesignPattern) -> str:
        """Get usage example for a design pattern"""
        examples = {
            DesignPattern.SINGLETON: "const instance = Singleton.getInstance()",
            DesignPattern.FACTORY: "const product = Factory.createProduct('A')",
            DesignPattern.OBSERVER: "subject.notify(new Event('update'))",
            DesignPattern.DECORATOR: "const decoratedObject = new Decorator(originalObject)",
            DesignPattern.STRATEGY: "context.setStrategy(new ConcreteStrategyA())",
            DesignPattern.ADAPTER: "const adapter = new Adapter(adaptee)",
            DesignPattern.FACADE: "facade.operation()",
            DesignPattern.ITERATOR: "for (const item of iterator) { process(item) }",
            DesignPattern.COMMAND: "invoker.execute(command)",
            DesignPattern.STATE: "context.setState(new ConcreteStateA())"
        }
        return examples.get(pattern, "// Example not available")
    
    def _initialize_keywords(self) -> List[str]:
        """Initialize list of NexusLang keywords"""
        return [
            "let", "var", "func", "return", "if", "else", "while", "for", "in",
            "true", "false", "none", "import", "module", "interface", "class"
        ]
    
    def _initialize_code_templates(self) -> List[CodeTemplate]:
        """Initialize code templates"""
        return [
            CodeTemplate(
                name="variable_declaration",
                description="Declare a new variable",
                template="let ${1:name}: ${2:Type} = ${3:value};",
                parameters=["name", "Type", "value"],
                usage="let x: Int = 42;",
                examples=["let count: Int = 0;", "let name: String = \"Alice\";"]
            ),
            CodeTemplate(
                name="function_declaration",
                description="Declare a function",
                template="func ${1:name}(${2:params}) -> ${3:Type} {\n    ${4:// Function body}\n    return ${5:value}\n}",
                parameters=["name", "params", "Type", "value"],
                usage="func add(a, b) -> Int { return a + b }",
                examples=["func greet(name: String) -> String { return \"Hello, \" + name }"]
            ),
            CodeTemplate(
                name="if_statement",
                description="Conditional statement",
                template="if ${1:condition} {\n    ${2:// Code to execute if true}\n} else {\n    ${3:// Code to execute if false}\n}",
                parameters=["condition"],
                usage="if x > 0 { print(\"positive\") } else { print(\"negative\") }",
                examples=["if age >= 18 { return \"adult\" } else { return \"minor\" }"]
            )
        ]
    
    def _initialize_completion_database(self) -> Dict[str, List[str]]:
        """Initialize completion database for different contexts"""
        return {
            "keywords": ["let", "var", "func", "if", "else", "while", "for", "return"],
            "types": ["Int", "Float", "String", "Bool", "Void", "Array", "Dictionary"],
            "functions": ["print", "len", "range", "map", "filter", "reduce"],
            "operators": ["+", "-", "*", "/", "%", "==", "!=", "<", ">", "<=", ">="]
        }
    
    def _initialize_domain_patterns(self) -> Dict[str, List[str]]:
        """Initialize patterns for different domains"""
        return {
            "ai_ml": [
                "neural_network", "data_preprocessing", "model_training", "prediction",
                "feature_engineering", "cross_validation", "hyperparameter_tuning"
            ],
            "embedded": [
                "pin_control", "sensor_reading", "interrupt_handling", "power_management",
                "communication_protocol", "real_time_execution"
            ],
            "web": [
                "api_endpoint", "data_binding", "component_lifecycle", "routing",
                "state_management", "middleware_handling"
            ],
            "quantum": [
                "qubit_operations", "quantum_gates", "entanglement", "superposition",
                "quantum_circuits", "measurement_operations"
            ]
        }


# Convenience functions
def get_code_completions(partial_code: str, position: int) -> List[CompletionSuggestion]:
    """Get code completions for partial code"""
    engine = CodeCompletionEngine()
    return engine.get_completions(partial_code, position)


def generate_code_documentation(code: str, element_type: str = "function") -> str:
    """Generate documentation for code"""
    engine = CodeCompletionEngine()
    return engine.generate_documentation(code, element_type)


def suggest_design_patterns(code_context: str, requirements: List[str]) -> List[Dict]:
    """Suggest design patterns based on context and requirements"""
    engine = CodeCompletionEngine()
    return engine.suggest_design_patterns(code_context, requirements)


def demo_code_assistance():
    """Demonstrate code assistance features"""
    print("=== AI CODE ASSISTANCE DEMO ===\n")
    
    engine = CodeCompletionEngine()
    
    # Demo 1: Code completion
    print("1. Code Completion Demo:")
    partial_code = "let "
    completions = engine.get_completions(partial_code, len(partial_code))
    for completion in completions[:5]:
        print(f"  - {completion.text} ({completion.type.value})")
    
    print("\n2. Documentation Generation Demo:")
    function_code = "func calculateSum(a: Int, b: Int) -> Int { return a + b }"
    documentation = engine.generate_documentation(function_code, "function")
    print(documentation)
    
    print("\n3. Design Pattern Suggestion Demo:")
    context = "Need to create different types of objects based on conditions"
    requirements = ["flexible object creation", "decouple creation logic"]
    patterns = engine.suggest_design_patterns(context, requirements)
    for pattern in patterns[:3]:
        print(f"  - {pattern['pattern']}: {pattern['description']} (score: {pattern['relevance_score']:.2f})")
    
    print("\n" + "="*50)


if __name__ == "__main__":
    demo_code_assistance()