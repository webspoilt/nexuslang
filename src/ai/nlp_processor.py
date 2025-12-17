"""
NexusLang AI-Native Natural Language Processing Layer
Translates natural language instructions into NexusLang code
"""

from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import re


class IntentType(Enum):
    """Types of user intents that can be recognized"""
    VARIABLE_DECLARATION = "variable_declaration"
    FUNCTION_CREATION = "function_creation"
    CONTROL_FLOW = "control_flow"
    DATA_PROCESSING = "data_processing"
    ITERATION = "iteration"
    CONDITIONAL = "conditional"
    LOGICAL_OPERATION = "logical_operation"
    COMPARISON = "comparison"
    ASSIGNMENT = "assignment"
    EXPRESSION = "expression"
    UNKNOWN = "unknown"


class DomainContext(Enum):
    """Programming domains for context-aware generation"""
    GENERAL = "general"
    AI_ML = "ai_ml"
    EMBEDDED = "embedded"
    QUANTUM = "quantum"
    WEB = "web"
    DATA_SCIENCE = "data_science"
    ALGORITHM = "algorithm"


@dataclass
class Intent:
    """Represents a parsed user intent"""
    type: IntentType
    confidence: float
    entities: Dict[str, Any]
    domain: DomainContext
    original_text: str


@dataclass
class CodePattern:
    """Represents a code generation pattern"""
    name: str
    template: str
    parameters: List[str]
    examples: List[str]
    domain: DomainContext


class NLPParser:
    """Natural Language to Code parser for NexusLang"""
    
    def __init__(self):
        self.intent_patterns = self._initialize_intent_patterns()
        self.code_patterns = self._initialize_code_patterns()
        self.vocabulary = self._initialize_vocabulary()
    
    def parse_intent(self, text: str) -> Intent:
        """Parse natural language text into structured intent"""
        text = text.lower().strip()
        
        # Detect domain
        domain = self._detect_domain(text)
        
        # Extract entities (variables, functions, values)
        entities = self._extract_entities(text)
        
        # Determine intent type
        intent_type = self._classify_intent(text)
        confidence = self._calculate_confidence(text, intent_type)
        
        return Intent(
            type=intent_type,
            confidence=confidence,
            entities=entities,
            domain=domain,
            original_text=text
        )
    
    def generate_code(self, intent: Intent) -> str:
        """Generate NexusLang code from intent"""
        if intent.confidence < 0.3:
            return self._generate_ambiguous_response(intent)
        
        try:
            if intent.type == IntentType.VARIABLE_DECLARATION:
                return self._generate_variable_declaration(intent)
            elif intent.type == IntentType.FUNCTION_CREATION:
                return self._generate_function_creation(intent)
            elif intent.type == IntentType.CONTROL_FLOW:
                return self._generate_control_flow(intent)
            elif intent.type == IntentType.DATA_PROCESSING:
                return self._generate_data_processing(intent)
            elif intent.type == IntentType.ITERATION:
                return self._generate_iteration(intent)
            elif intent.type == IntentType.CONDITIONAL:
                return self._generate_conditional(intent)
            elif intent.type == IntentType.ASSIGNMENT:
                return self._generate_assignment(intent)
            else:
                return self._generate_expression(intent)
        except Exception as e:
            return f"// Error generating code: {str(e)}\n// Please rephrase your request"
    
    def _detect_domain(self, text: str) -> DomainContext:
        """Detect the programming domain from text"""
        domain_keywords = {
            DomainContext.AI_ML: ['model', 'train', 'predict', 'neural', 'machine learning', 'ai', 'ml'],
            DomainContext.EMBEDDED: ['sensor', 'arduino', 'microcontroller', 'hardware', 'pin'],
            DomainContext.QUANTUM: ['qubit', 'quantum', 'entanglement', 'superposition'],
            DomainContext.WEB: ['html', 'css', 'javascript', 'web', 'frontend', 'backend', 'api'],
            DomainContext.DATA_SCIENCE: ['data', 'analysis', 'statistics', 'visualization', 'pandas'],
            DomainContext.ALGORITHM: ['sort', 'search', 'algorithm', 'complexity', 'optimization']
        }
        
        for domain, keywords in domain_keywords.items():
            if any(keyword in text for keyword in keywords):
                return domain
        
        return DomainContext.GENERAL
    
    def _extract_entities(self, text: str) -> Dict[str, Any]:
        """Extract entities like variables, functions, values from text"""
        entities = {}
        
        # Extract variable names (camelCase or snake_case patterns)
        var_patterns = [
            r'\b(?:create|make|define)\s+(?:a\s+)?variable\s+(\w+)',
            r'\blet\s+(\w+)',
            r'\bset\s+(\w+)',
            r'\b(\w+)\s*=\s*'
        ]
        
        for pattern in var_patterns:
            match = re.search(pattern, text)
            if match:
                entities['variable_name'] = match.group(1)
                break
        
        # Extract function names
        func_patterns = [
            r'\b(?:create|make|define)\s+(?:a\s+)?function\s+(\w+)',
            r'\bfunc\s+(\w+)',
            r'\b(\w+)\s*\('
        ]
        
        for pattern in func_patterns:
            match = re.search(pattern, text)
            if match:
                entities['function_name'] = match.group(1)
                break
        
        # Extract values (numbers, strings)
        number_match = re.search(r'\b(\d+(?:\.\d+)?)\b', text)
        if number_match:
            entities['value'] = float(number_match.group(1)) if '.' in number_match.group(1) else int(number_match.group(1))
        
        string_match = re.search(r'"([^"]*)"', text)
        if string_match:
            entities['string_value'] = string_match.group(1)
        
        # Extract types
        type_patterns = [
            r'\b(?:type|as|of\s+type)\s+(\w+)',
            r'\b(\w+)\s*:\s*(\w+)'
        ]
        
        for pattern in type_patterns:
            match = re.search(pattern, text)
            if match:
                entities['type'] = match.group(-1)  # Get the last group
                break
        
        return entities
    
    def _classify_intent(self, text: str) -> IntentType:
        """Classify the intent type from text"""
        intent_keywords = {
            IntentType.VARIABLE_DECLARATION: ['create variable', 'make variable', 'define variable', 'let'],
            IntentType.FUNCTION_CREATION: ['create function', 'make function', 'define function', 'func'],
            IntentType.CONTROL_FLOW: ['if', 'else', 'condition', 'when', 'unless'],
            IntentType.ITERATION: ['loop', 'repeat', 'for', 'while', 'iterate'],
            IntentType.DATA_PROCESSING: ['process data', 'analyze', 'compute', 'calculate'],
            IntentType.CONDITIONAL: ['if', 'else if', 'when', 'condition'],
            IntentType.ASSIGNMENT: ['set', 'assign', 'store', 'equal'],
            IntentType.LOGICAL_OPERATION: ['and', 'or', 'not', 'logical'],
            IntentType.COMPARISON: ['greater than', 'less than', 'equal to', 'compare']
        }
        
        for intent_type, keywords in intent_keywords.items():
            if any(keyword in text for keyword in keywords):
                return intent_type
        
        return IntentType.EXPRESSION
    
    def _calculate_confidence(self, text: str, intent_type: IntentType) -> float:
        """Calculate confidence score for intent classification"""
        confidence = 0.0
        
        # Base confidence for intent type
        intent_keywords = {
            IntentType.VARIABLE_DECLARATION: 3,
            IntentType.FUNCTION_CREATION: 3,
            IntentType.CONTROL_FLOW: 2,
            IntentType.ITERATION: 2,
            IntentType.DATA_PROCESSING: 2,
            IntentType.CONDITIONAL: 2,
            IntentType.ASSIGNMENT: 2,
            IntentType.LOGICAL_OPERATION: 1,
            IntentType.COMPARISON: 1,
            IntentType.EXPRESSION: 0.5
        }
        
        if intent_type in intent_keywords:
            confidence += intent_keywords[intent_type] * 0.1
        
        # Boost confidence for specific keywords
        if any(keyword in text for keyword in ['create', 'make', 'define', 'let', 'func']):
            confidence += 0.3
        
        # Boost confidence for clear action words
        if any(keyword in text for keyword in ['if', 'for', 'while', 'return']):
            confidence += 0.2
        
        # Reduce confidence for very short or unclear text
        if len(text.split()) < 3:
            confidence *= 0.5
        
        return min(confidence, 1.0)
    
    def _generate_variable_declaration(self, intent: Intent) -> str:
        """Generate variable declaration code"""
        entities = intent.entities
        var_name = entities.get('variable_name', 'myVar')
        value = entities.get('value', entities.get('string_value', '0'))
        var_type = entities.get('type', 'Int')
        
        if 'string_value' in entities:
            value_str = f'"{value}"'
            if var_type == 'Int':
                var_type = 'String'
        else:
            value_str = str(value)
        
        return f"let {var_name}: {var_type} = {value_str};"
    
    def _generate_function_creation(self, intent: Intent) -> str:
        """Generate function creation code"""
        entities = intent.entities
        func_name = entities.get('function_name', 'myFunction')
        
        return f"""func {func_name}() -> Void {{
    // Function body - please specify what this function should do
    return
}}"""
    
    def _generate_control_flow(self, intent: Intent) -> str:
        """Generate control flow code"""
        if 'if' in intent.original_text.lower():
            return """if condition {
    // Do something
} else {
    // Do something else
}"""
        elif 'for' in intent.original_text.lower():
            return """for item in items {
    // Process each item
}"""
        elif 'while' in intent.original_text.lower():
            return """while condition {
    // Loop while condition is true
}"""
        else:
            return "// Control flow - please be more specific"
    
    def _generate_data_processing(self, intent: Intent) -> str:
        """Generate data processing code"""
        return """// Data processing operations
let processedData = data.map(item => {
    // Process each item
    return processedValue
})"""
    
    def _generate_iteration(self, intent: Intent) -> str:
        """Generate iteration code"""
        return """for item in collection {
    // Process each item
    print(item)
}"""
    
    def _generate_conditional(self, intent: Intent) -> str:
        """Generate conditional code"""
        return """if condition {
    // Handle true case
} else {
    // Handle false case
}"""
    
    def _generate_assignment(self, intent: Intent) -> str:
        """Generate assignment code"""
        entities = intent.entities
        var_name = entities.get('variable_name', 'variable')
        value = entities.get('value', entities.get('string_value', '0'))
        
        if 'string_value' in entities:
            value_str = f'"{value}"'
        else:
            value_str = str(value)
        
        return f"{var_name} = {value_str};"
    
    def _generate_expression(self, intent: Intent) -> str:
        """Generate expression code"""
        return "// Expression - please provide more context"
    
    def _generate_ambiguous_response(self, intent: Intent) -> str:
        """Generate response for ambiguous intents"""
        return f"""// Ambiguous request (confidence: {intent.confidence:.2f})
// Please provide more specific details about what you want to create.
// Examples:
// - "Create a variable called x with value 42"
// - "Make a function called calculate that returns the sum of two numbers"
// - "Create a loop that processes items in a list" """
    
    def _initialize_intent_patterns(self) -> Dict[IntentType, List[str]]:
        """Initialize patterns for intent recognition"""
        return {
            IntentType.VARIABLE_DECLARATION: [
                "create a variable",
                "make a variable",
                "define a variable",
                "let me create",
                "set up a variable"
            ],
            IntentType.FUNCTION_CREATION: [
                "create a function",
                "make a function",
                "define a function",
                "create a method",
                "build a function"
            ],
            IntentType.CONTROL_FLOW: [
                "if something",
                "when condition",
                "unless condition",
                "conditional logic"
            ],
            IntentType.ITERATION: [
                "loop through",
                "repeat for each",
                "iterate over",
                "process all items"
            ]
        }
    
    def _initialize_code_patterns(self) -> List[CodePattern]:
        """Initialize code generation patterns"""
        return [
            CodePattern(
                name="simple_variable",
                template="let {name}: {type} = {value};",
                parameters=["name", "type", "value"],
                examples=["let x: Int = 42;"],
                domain=DomainContext.GENERAL
            ),
            CodePattern(
                name="function",
                template="func {name}({params}) -> {return_type} {{\n    {body}\n}}",
                parameters=["name", "params", "return_type", "body"],
                examples=["func add(a, b) -> Int { return a + b }"],
                domain=DomainContext.GENERAL
            ),
            CodePattern(
                name="ai_model",
                template="// AI Model structure\nlet {model_name} = createModel({config});",
                parameters=["model_name", "config"],
                examples=["let classifier = createModel(config);"],
                domain=DomainContext.AI_ML
            )
        ]
    
    def _initialize_vocabulary(self) -> Dict[str, str]:
        """Initialize vocabulary mapping for natural language"""
        return {
            "create": "let",
            "make": "let",
            "define": "let",
            "function": "func",
            "method": "func",
            "variable": "variable",
            "number": "Int",
            "integer": "Int",
            "float": "Float",
            "text": "String",
            "string": "String",
            "boolean": "Bool",
            "bool": "Bool",
            "true": "true",
            "false": "false"
        }


# Convenience functions
def process_natural_language(text: str) -> Tuple[Intent, str]:
    """Process natural language text and return intent and generated code"""
    parser = NLPParser()
    intent = parser.parse_intent(text)
    code = parser.generate_code(intent)
    return intent, code


def demo_nlp_to_code():
    """Demonstrate natural language to code conversion"""
    examples = [
        "Create a variable called x with value 42",
        "Make a function called greet that returns 'Hello World'",
        "Create a loop that prints numbers from 1 to 10",
        "Set up a variable named name with value 'Alice'",
        "Define a function calculate that adds two numbers"
    ]
    
    print("=== NATURAL LANGUAGE TO CODE DEMO ===\n")
    
    for i, example in enumerate(examples, 1):
        print(f"Example {i}: '{example}'")
        intent, code = process_natural_language(example)
        print(f"Intent: {intent.type.value} (confidence: {intent.confidence:.2f})")
        print(f"Generated Code:\n{code}")
        print("-" * 50)


if __name__ == "__main__":
    demo_nlp_to_code()