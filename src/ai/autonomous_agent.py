"""
NexusLang Context-Aware Autonomous Agent
Refines user intent, generates testable code, and provides adaptive explanations
"""

from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import json
import re
from datetime import datetime


class InteractionMode(Enum):
    """Modes of interaction with the user"""
    TUTORIAL = "tutorial"
    DEVELOPMENT = "development"
    DEBUGGING = "debugging"
    OPTIMIZATION = "optimization"
    LEARNING = "learning"


class CodeQuality(Enum):
    """Code quality assessment levels"""
    EXCELLENT = "excellent"
    GOOD = "good"
    ACCEPTABLE = "acceptable"
    NEEDS_IMPROVEMENT = "needs_improvement"
    POOR = "poor"


@dataclass
class UserContext:
    """Represents the current user context and session state"""
    session_id: str
    interaction_mode: InteractionMode
    domain: str
    experience_level: str  # "beginner", "intermediate", "advanced"
    preferences: Dict[str, Any] = field(default_factory=dict)
    conversation_history: List[Dict] = field(default_factory=list)
    code_patterns_used: List[str] = field(default_factory=list)
    error_patterns: List[str] = field(default_factory=list)


@dataclass
class IntentRefinement:
    """Represents a refined and validated user intent"""
    original_intent: str
    refined_intent: str
    confidence: float
    entities: Dict[str, Any]
    clarifications: List[str]
    assumptions: List[str]
    validation_results: Dict[str, bool]
    suggestions: List[str]


@dataclass
class GeneratedCode:
    """Represents generated code with metadata"""
    code: str
    explanation: str
    tests: List[str]
    complexity_score: float
    quality_score: float
    execution_time_estimate: float
    memory_usage_estimate: float
    design_patterns: List[str]
    documentation: str


class AutonomousAgent:
    """Context-aware autonomous agent for NexusLang development"""
    
    def __init__(self):
        self.user_contexts: Dict[str, UserContext] = {}
        self.code_templates = self._initialize_code_templates()
        self.validation_rules = self._initialize_validation_rules()
        self.quality_metrics = self._initialize_quality_metrics()
        self.learning_patterns = self._initialize_learning_patterns()
    
    def process_user_intent(self, 
                           user_input: str, 
                           session_id: str) -> IntentRefinement:
        """Process and refine user intent"""
        # Get or create user context
        context = self._get_or_create_context(session_id)
        
        # Parse the intent
        original_intent = user_input.strip()
        refined_intent = self._refine_intent(original_intent, context)
        entities = self._extract_entities(original_intent)
        
        # Generate clarifications if needed
        clarifications = self._generate_clarifications(refined_intent, entities)
        
        # Validate intent
        validation_results = self._validate_intent(refined_intent, entities)
        
        # Generate suggestions
        suggestions = self._generate_suggestions(refined_intent, context)
        
        # Calculate confidence
        confidence = self._calculate_intent_confidence(
            original_intent, refined_intent, validation_results
        )
        
        # Track assumptions
        assumptions = self._identify_assumptions(refined_intent, entities)
        
        return IntentRefinement(
            original_intent=original_intent,
            refined_intent=refined_intent,
            confidence=confidence,
            entities=entities,
            clarifications=clarifications,
            assumptions=assumptions,
            validation_results=validation_results,
            suggestions=suggestions
        )
    
    def generate_testable_code(self, 
                              intent_refinement: IntentRefinement, 
                              context: UserContext) -> GeneratedCode:
        """Generate testable code based on refined intent"""
        
        # Determine code generation strategy
        strategy = self._determine_generation_strategy(intent_refinement, context)
        
        # Generate base code
        code = self._generate_base_code(intent_refinement, strategy)
        
        # Generate tests
        tests = self._generate_tests(code, intent_refinement)
        
        # Calculate quality metrics
        quality_score = self._assess_code_quality(code, intent_refinement)
        complexity_score = self._calculate_complexity(code)
        execution_time_estimate = self._estimate_execution_time(code)
        memory_usage_estimate = self._estimate_memory_usage(code)
        
        # Generate explanation
        explanation = self._generate_explanation(code, intent_refinement, context)
        
        # Generate documentation
        documentation = self._generate_comprehensive_documentation(code, intent_refinement)
        
        # Identify design patterns
        design_patterns = self._identify_design_patterns(code)
        
        return GeneratedCode(
            code=code,
            explanation=explanation,
            tests=tests,
            complexity_score=complexity_score,
            quality_score=quality_score,
            execution_time_estimate=execution_time_estimate,
            memory_usage_estimate=memory_usage_estimate,
            design_patterns=design_patterns,
            documentation=documentation
        )
    
    def provide_adaptive_explanation(self, 
                                   generated_code: GeneratedCode, 
                                   user_context: UserContext,
                                   explanation_type: str = "beginner") -> str:
        """Provide adaptive explanations based on user context and experience level"""
        
        if user_context.experience_level == "beginner":
            return self._generate_beginner_explanation(generated_code, user_context)
        elif user_context.experience_level == "intermediate":
            return self._generate_intermediate_explanation(generated_code, user_context)
        else:
            return self._generate_advanced_explanation(generated_code, user_context)
    
    def learn_from_interaction(self, 
                              session_id: str, 
                              user_feedback: Dict[str, Any]) -> None:
        """Learn from user interactions to improve future responses"""
        context = self._get_or_create_context(session_id)
        
        # Update experience level based on feedback
        if user_feedback.get("understood", False):
            # User found the explanation helpful
            context.experience_level = self._adjust_experience_level(
                context.experience_level, "positive"
            )
        
        # Learn code patterns
        if user_feedback.get("code_helpful", False):
            code_patterns = user_feedback.get("code_patterns", [])
            context.code_patterns_used.extend(code_patterns)
        
        # Learn error patterns
        if user_feedback.get("had_errors", False):
            error_patterns = user_feedback.get("error_types", [])
            context.error_patterns.extend(error_patterns)
        
        # Update preferences
        for key, value in user_feedback.get("preferences", {}).items():
            context.preferences[key] = value
        
        # Add to conversation history
        context.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "type": "learning_feedback",
            "data": user_feedback
        })
    
    def get_interaction_recommendations(self, session_id: str) -> List[str]:
        """Get recommendations for improving the interaction"""
        context = self._get_or_create_context(session_id)
        recommendations = []
        
        # Analyze conversation patterns
        if len(context.conversation_history) > 10:
            recent_issues = [
                entry for entry in context.conversation_history[-10:]
                if entry.get("type") == "error"
            ]
            
            if len(recent_issues) > 3:
                recommendations.append(
                    "Consider switching to Tutorial mode for guided learning"
                )
        
        # Check code patterns
        if len(context.code_patterns_used) > 5:
            if "variable_declaration" in context.code_patterns_used:
                recommendations.append(
                    "You're using variables frequently - want to learn about functions?"
                )
        
        # Check experience level
        if context.experience_level == "beginner":
            recommendations.append(
                "Start with simple programs before moving to complex algorithms"
            )
        
        return recommendations
    
    def _get_or_create_context(self, session_id: str) -> UserContext:
        """Get existing or create new user context"""
        if session_id not in self.user_contexts:
            self.user_contexts[session_id] = UserContext(
                session_id=session_id,
                interaction_mode=InteractionMode.DEVELOPMENT,
                domain="general",
                experience_level="beginner"
            )
        return self.user_contexts[session_id]
    
    def _refine_intent(self, original_intent: str, context: UserContext) -> str:
        """Refine and clarify user intent"""
        intent = original_intent.lower()
        
        # Common refinements based on context
        if "create" in intent and "variable" in intent:
            return "Create a new variable with appropriate type and value"
        elif "create" in intent and "function" in intent:
            return "Create a function with parameters and return type"
        elif "loop" in intent or "iterate" in intent:
            return "Create a loop to process a collection of items"
        elif "if" in intent or "condition" in intent:
            return "Create a conditional statement based on a condition"
        elif "calculate" in intent or "compute" in intent:
            return "Create code to perform calculations"
        else:
            return f"Implement: {original_intent}"
    
    def _extract_entities(self, intent: str) -> Dict[str, Any]:
        """Extract entities from user intent"""
        entities = {}
        
        # Extract variable names
        var_patterns = [
            r'\b(?:create|make|define)\s+(?:a\s+)?variable\s+(?:called\s+)?(\w+)',
            r'\blet\s+(\w+)',
            r'\bvariable\s+(?:named|called)\s+(\w+)'
        ]
        
        for pattern in var_patterns:
            match = re.search(pattern, intent)
            if match:
                entities["variable_name"] = match.group(1)
                break
        
        # Extract function names
        func_patterns = [
            r'\b(?:create|make|define)\s+(?:a\s+)?function\s+(?:called\s+)?(\w+)',
            r'\bfunction\s+(?:named|called)\s+(\w+)',
            r'\bfunc\s+(\w+)'
        ]
        
        for pattern in func_patterns:
            match = re.search(pattern, intent)
            if match:
                entities["function_name"] = match.group(1)
                break
        
        # Extract values
        number_match = re.search(r'\b(\d+(?:\.\d+)?)\b', intent)
        if number_match:
            entities["value"] = float(number_match.group(1)) if '.' in number_match.group(1) else int(number_match.group(1))
        
        string_match = re.search(r'"([^"]*)"', intent)
        if string_match:
            entities["string_value"] = string_match.group(1)
        
        # Extract types
        type_keywords = {
            "number": "Int", "integer": "Int", "int": "Int",
            "float": "Float", "decimal": "Float",
            "text": "String", "string": "String", "text": "String",
            "boolean": "Bool", "bool": "Bool",
            "true": "true", "false": "false"
        }
        
        for keyword, type_name in type_keywords.items():
            if keyword in intent:
                entities["type"] = type_name
                break
        
        return entities
    
    def _generate_clarifications(self, intent: str, entities: Dict[str, Any]) -> List[str]:
        """Generate clarification questions if needed"""
        clarifications = []
        
        if "variable" in intent and "type" not in entities:
            clarifications.append("What type should this variable be? (Int, String, Bool, etc.)")
        
        if "variable" in intent and "value" not in entities:
            clarifications.append("What initial value should this variable have?")
        
        if "function" in intent and "function_name" not in entities:
            clarifications.append("What should this function be called?")
        
        if "function" in intent and "parameters" not in entities:
            clarifications.append("Does this function need any parameters?")
        
        if "loop" in intent and "collection" not in entities:
            clarifications.append("What collection should this loop iterate over?")
        
        return clarifications
    
    def _validate_intent(self, intent: str, entities: Dict[str, Any]) -> Dict[str, bool]:
        """Validate user intent for feasibility and completeness"""
        validation = {}
        
        # Check if intent is meaningful
        validation["has_keywords"] = any(keyword in intent.lower() for keyword in 
                                       ["create", "make", "define", "let", "func", "if", "for", "while"])
        
        # Check if entities are consistent
        if "variable" in intent:
            validation["has_variable_name"] = "variable_name" in entities
            validation["has_type"] = "type" in entities or "value" in entities
        
        if "function" in intent:
            validation["has_function_name"] = "function_name" in entities
            validation["has_return_type"] = "type" in entities
        
        # Check for impossible combinations
        validation["is_feasible"] = self._check_feasibility(intent, entities)
        
        return validation
    
    def _check_feasibility(self, intent: str, entities: Dict[str, Any]) -> bool:
        """Check if the intent is technically feasible"""
        # Simple feasibility check
        if "function" in intent and "function_name" in entities:
            return True
        if "variable" in intent and "variable_name" in entities:
            return True
        if any(keyword in intent for keyword in ["if", "loop", "for", "while"]):
            return True
        
        return False
    
    def _generate_suggestions(self, intent: str, context: UserContext) -> List[str]:
        """Generate helpful suggestions based on intent and context"""
        suggestions = []
        
        if "variable" in intent:
            suggestions.extend([
                "Consider using 'let' for constants or 'var' for mutable variables",
                "Add type annotations for better code clarity",
                "Choose meaningful variable names that describe their purpose"
            ])
        
        if "function" in intent:
            suggestions.extend([
                "Keep functions focused on a single responsibility",
                "Use descriptive function names that indicate what they do",
                "Consider the parameters and return type carefully",
                "Add documentation explaining the function's purpose"
            ])
        
        if "loop" in intent:
            suggestions.extend([
                "Choose the right loop type: 'for' for iterations, 'while' for conditions",
                "Use meaningful variable names in loops (item, index, element)",
                "Consider using 'break' and 'continue' for flow control"
            ])
        
        return suggestions
    
    def _calculate_intent_confidence(self, 
                                   original: str, 
                                   refined: str, 
                                   validation: Dict[str, bool]) -> float:
        """Calculate confidence score for the refined intent"""
        confidence = 0.0
        
        # Base confidence from validation
        if validation.get("is_feasible", False):
            confidence += 0.4
        
        # Bonus for having necessary entities
        entity_bonus = sum(1 for key in ["has_variable_name", "has_function_name", "has_type"] 
                          if validation.get(key, False))
        confidence += entity_bonus * 0.15
        
        # Bonus for clear keywords
        if any(keyword in original.lower() for keyword in ["create", "make", "define"]):
            confidence += 0.2
        
        # Penalty for too vague intent
        if len(original.split()) < 3:
            confidence *= 0.7
        
        return min(confidence, 1.0)
    
    def _identify_assumptions(self, intent: str, entities: Dict[str, Any]) -> List[str]:
        """Identify assumptions made during intent processing"""
        assumptions = []
        
        if "variable" in intent and "type" not in entities:
            assumptions.append("Assuming default type (Int) for variable")
        
        if "variable" in intent and "value" not in entities:
            assumptions.append("Assuming initial value of 0 for numeric variables")
        
        if "function" in intent and "return_type" not in entities:
            assumptions.append("Assuming return type Void for function")
        
        if "function" in intent and "parameters" not in entities:
            assumptions.append("Assuming function takes no parameters")
        
        return assumptions
    
    def _determine_generation_strategy(self, 
                                     intent_refinement: IntentRefinement, 
                                     context: UserContext) -> str:
        """Determine the best code generation strategy"""
        if intent_refinement.confidence > 0.8:
            return "direct_generation"
        elif intent_refinement.confidence > 0.5:
            return "guided_generation"
        else:
            return "interactive_generation"
    
    def _generate_base_code(self, intent_refinement: IntentRefinement, strategy: str) -> str:
        """Generate base code based on refined intent"""
        intent = intent_refinement.refined_intent
        entities = intent_refinement.entities
        
        if "variable" in intent:
            var_name = entities.get("variable_name", "myVar")
            var_type = entities.get("type", "Int")
            value = entities.get("value", entities.get("string_value", "0"))
            
            if "string_value" in entities:
                value_str = f'"{value}"'
                if var_type == "Int":
                    var_type = "String"
            else:
                value_str = str(value)
            
            return f"let {var_name}: {var_type} = {value_str};"
        
        elif "function" in intent:
            func_name = entities.get("function_name", "myFunction")
            return f"""func {func_name}() -> Void {{
    // Function implementation
    return
}}"""
        
        elif "loop" in intent:
            return """for item in collection {
    // Process each item
}"""
        
        elif "if" in intent or "condition" in intent:
            return """if condition {
    // Handle true case
} else {
    // Handle false case
}"""
        
        else:
            return "// Implementation based on: " + intent_refinement.original_intent
    
    def _generate_tests(self, code: str, intent_refinement: IntentRefinement) -> List[str]:
        """Generate test cases for the generated code"""
        tests = []
        
        if "variable" in intent_refinement.refined_intent:
            var_name = intent_refinement.entities.get("variable_name", "myVar")
            var_type = intent_refinement.entities.get("type", "Int")
            
            if var_type == "Int":
                tests.extend([
                    f"assert({var_name} == 0, 'Variable should be initialized correctly')",
                    f"assert(typeof {var_name} == 'Int', 'Variable should be Int type')"
                ])
            elif var_type == "String":
                tests.extend([
                    f"assert({var_name} != none, 'Variable should not be none')",
                    f"assert(typeof {var_name} == 'String', 'Variable should be String type')"
                ])
        
        elif "function" in intent_refinement.refined_intent:
            func_name = intent_refinement.entities.get("function_name", "myFunction")
            tests.extend([
                f"assert(typeof {func_name} == 'function', '{func_name} should be a function')",
                f"// Test {func_name} execution"
            ])
        
        return tests
    
    def _assess_code_quality(self, code: str, intent_refinement: IntentRefinement) -> float:
        """Assess the quality of generated code"""
        quality_score = 0.0
        
        # Check for basic quality indicators
        if "let" in code or "var" in code:
            quality_score += 0.2
        
        if ":" in code:  # Type annotation
            quality_score += 0.2
        
        if "=" in code:  # Initialization
            quality_score += 0.2
        
        if "return" in code:
            quality_score += 0.2
        
        # Penalize very short or incomplete code
        if len(code.strip()) < 10:
            quality_score *= 0.5
        
        return min(quality_score, 1.0)
    
    def _calculate_complexity(self, code: str) -> float:
        """Calculate code complexity score"""
        complexity = 0.0
        
        # Count nested structures
        brace_count = code.count('{') + code.count('}')
        complexity += brace_count * 0.1
        
        # Count operators
        operator_count = len(re.findall(r'[+\-*/%=<>!&|]', code))
        complexity += operator_count * 0.05
        
        # Count function calls
        function_count = len(re.findall(r'\w+\(', code))
        complexity += function_count * 0.1
        
        return min(complexity, 1.0)
    
    def _estimate_execution_time(self, code: str) -> float:
        """Estimate execution time in milliseconds"""
        # Simple estimation based on code complexity
        complexity = self._calculate_complexity(code)
        return complexity * 10 + 1  # Base time + complexity factor
    
    def _estimate_memory_usage(self, code: str) -> float:
        """Estimate memory usage in KB"""
        # Simple estimation
        return len(code) * 0.1 + 1  # Base + size factor
    
    def _generate_explanation(self, 
                            code: GeneratedCode, 
                            intent_refinement: IntentRefinement, 
                            context: UserContext) -> str:
        """Generate explanation for the generated code"""
        return f"""The generated code implements: {intent_refinement.original_intent}
            
This code has a quality score of {code.quality_score:.2f}/1.0 and an estimated 
execution time of {code.execution_time_estimate:.2f}ms."""
    
    def _generate_comprehensive_documentation(self, 
                                            code: str, 
                                            intent_refinement: IntentRefinement) -> str:
        """Generate comprehensive documentation"""
        return f"""/**
 * Auto-generated code implementing: {intent_refinement.original_intent}
 * 
 * @description {intent_refinement.refined_intent}
 * @author NexusLang AI Assistant
 * @version 1.0
 * @complexity {self._calculate_complexity(code):.2f}
 * @estimated_execution_time {self._estimate_execution_time(code):.2f}ms
 */
{code}"""
    
    def _identify_design_patterns(self, code: str) -> List[str]:
        """Identify design patterns in the generated code"""
        patterns = []
        
        if "if" in code and "else" in code:
            patterns.append("conditional_logic")
        
        if "for" in code:
            patterns.append("iteration_pattern")
        
        if "let" in code and ":" in code:
            patterns.append("typed_declaration")
        
        return patterns
    
    def _generate_beginner_explanation(self, generated_code: GeneratedCode, context: UserContext) -> str:
        """Generate explanation for beginners"""
        return f"""This code is like writing a recipe. Here's what it does:
        
1. The code performs: {generated_code.explanation}
2. It's written to be simple and easy to understand
3. Each part has a specific purpose
4. You can run this code to see what happens

Try running it to see the results!"""
    
    def _generate_intermediate_explanation(self, generated_code: GeneratedCode, context: UserContext) -> str:
        """Generate explanation for intermediate users"""
        return f"""Code Analysis:
- Quality Score: {generated_code.quality_score:.2f}/1.0
- Complexity: {generated_code.complexity_score:.2f}
- Design Patterns: {', '.join(generated_code.design_patterns) if generated_code.design_patterns else 'None identified'}

The code follows good practices and should be efficient."""
    
    def _generate_advanced_explanation(self, generated_code: GeneratedCode, context: UserContext) -> str:
        """Generate explanation for advanced users"""
        return f"""Advanced Code Analysis:
- Quality Score: {generated_code.quality_score:.2f}
- Cyclomatic Complexity: {generated_code.complexity_score:.2f}
- Memory Estimate: {generated_code.memory_usage_estimate:.1f}KB
- Execution Time: {generated_code.execution_time_estimate:.2f}ms
- Patterns: {generated_code.design_patterns}

Consider optimization opportunities and refactoring based on these metrics."""
    
    def _adjust_experience_level(self, current_level: str, feedback: str) -> str:
        """Adjust experience level based on feedback"""
        levels = ["beginner", "intermediate", "advanced"]
        current_index = levels.index(current_level) if current_level in levels else 0
        
        if feedback == "positive":
            return levels[min(current_index + 1, len(levels) - 1)]
        else:
            return levels[max(current_index - 1, 0)]
    
    def _initialize_code_templates(self) -> Dict[str, str]:
        """Initialize code generation templates"""
        return {
            "variable": "let ${name}: ${type} = ${value};",
            "function": "func ${name}(${params}) -> ${return_type} {\n    ${body}\n}",
            "if_statement": "if ${condition} {\n    ${then_branch}\n} else {\n    ${else_branch}\n}",
            "for_loop": "for ${item} in ${collection} {\n    ${body}\n}",
            "while_loop": "while ${condition} {\n    ${body}\n}"
        }
    
    def _initialize_validation_rules(self) -> Dict[str, Any]:
        """Initialize intent validation rules"""
        return {
            "min_keywords": 1,
            "max_length": 500,
            "allowed_chars": r"^[a-zA-Z0-9\s\-_\.\"'(){}[\]:;]*$"
        }
    
    def _initialize_quality_metrics(self) -> Dict[str, float]:
        """Initialize code quality assessment metrics"""
        return {
            "naming_convention": 0.2,
            "type_annotations": 0.2,
            "initialization": 0.2,
            "return_statements": 0.2,
            "error_handling": 0.2
        }
    
    def _initialize_learning_patterns(self) -> Dict[str, List[str]]:
        """Initialize learning patterns for user behavior"""
        return {
            "beginner_patterns": [
                "simple variable creation",
                "basic function calls",
                "elementary conditions"
            ],
            "intermediate_patterns": [
                "function definitions",
                "loop structures",
                "data manipulation"
            ],
            "advanced_patterns": [
                "complex algorithms",
                "design patterns",
                "optimization techniques"
            ]
        }


# Convenience functions
def create_autonomous_agent() -> AutonomousAgent:
    """Create a new autonomous agent instance"""
    return AutonomousAgent()


def demo_autonomous_agent():
    """Demonstrate the autonomous agent capabilities"""
    print("=== AUTONOMOUS AGENT DEMO ===\n")
    
    agent = create_autonomous_agent()
    session_id = "demo_session_123"
    
    # Demo 1: Intent processing
    print("1. Intent Processing:")
    user_input = "Create a variable called count with value 42"
    intent_refinement = agent.process_user_intent(user_input, session_id)
    
    print(f"Original: {intent_refinement.original_intent}")
    print(f"Refined: {intent_refinement.refined_intent}")
    print(f"Confidence: {intent_refinement.confidence:.2f}")
    print(f"Entities: {intent_refinement.entities}")
    
    # Demo 2: Code generation
    print("\n2. Testable Code Generation:")
    context = agent._get_or_create_context(session_id)
    generated_code = agent.generate_testable_code(intent_refinement, context)
    
    print(f"Generated Code:\n{generated_code.code}")
    print(f"Quality Score: {generated_code.quality_score:.2f}")
    print(f"Complexity: {generated_code.complexity_score:.2f}")
    
    # Demo 3: Adaptive explanation
    print("\n3. Adaptive Explanation:")
    explanation = agent.provide_adaptive_explanation(generated_code, context, "beginner")
    print(explanation)
    
    # Demo 4: Learning from feedback
    print("\n4. Learning from Interaction:")
    feedback = {
        "understood": True,
        "code_helpful": True,
        "code_patterns": ["variable_declaration"],
        "preferences": {"explanation_style": "detailed"}
    }
    agent.learn_from_interaction(session_id, feedback)
    
    recommendations = agent.get_interaction_recommendations(session_id)
    print("Recommendations:")
    for rec in recommendations:
        print(f"  - {rec}")
    
    print("\n" + "="*50)


if __name__ == "__main__":
    demo_autonomous_agent()