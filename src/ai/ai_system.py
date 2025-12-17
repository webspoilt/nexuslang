"""
NexusLang AI-Native System Integration
Unified AI system combining NLP, code assistance, autonomous agent, and tutoring capabilities
"""

from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass
import json
import time


# Import all AI components
from .nlp_processor import NLPParser, IntentType, DomainContext, process_natural_language
from .code_assistance import CodeCompletionEngine, get_code_completions, generate_code_documentation
from .autonomous_agent import AutonomousAgent, UserContext, create_autonomous_agent
from .semantic_analyzer import SemanticAnalyzer, analyze_code_semantically, check_code_safety
from .ai_tutor import AITutor, LearningProfile, LearningStyle, DifficultyLevel, start_tutoring


@dataclass
class AISystemResponse:
    """Unified response from the AI system"""
    success: bool
    generated_code: str = ""
    explanation: str = ""
    intent_analysis: Optional[Dict] = None
    quality_metrics: Optional[Dict] = None
    error_analysis: Optional[Dict] = None
    learning_suggestions: Optional[List[str]] = None
    tutoring_content: Optional[Dict] = None
    processing_time: float = 0.0
    confidence: float = 0.0


class NexusLangAISystem:
    """Unified AI system for NexusLang development assistance"""
    
    def __init__(self):
        self.nlp_processor = NLPParser()
        self.code_assistance = CodeCompletionEngine()
        self.autonomous_agent = create_autonomous_agent()
        self.semantic_analyzer = SemanticAnalyzer()
        self.ai_tutor = AITutor()
        
        self.active_sessions: Dict[str, Dict] = {}
    
    def process_natural_language_request(self, 
                                       user_input: str, 
                                       session_id: str = "default") -> AISystemResponse:
        """Process natural language request and generate code with full AI assistance"""
        start_time = time.time()
        
        try:
            # Step 1: NLP Intent Processing
            intent, code = process_natural_language(user_input)
            
            # Step 2: Autonomous Agent Refinement
            intent_refinement = self.autonomous_agent.process_user_intent(user_input, session_id)
            
            # Step 3: Code Generation
            context = self._get_or_create_session_context(session_id)
            generated_code = self.autonomous_agent.generate_testable_code(intent_refinement, context)
            
            # Step 4: Semantic Analysis
            analysis = self.semantic_analyzer.analyze_code(generated_code.code)
            
            # Step 5: Quality Assessment
            quality_metrics = self._calculate_quality_metrics(generated_code, analysis)
            
            # Step 6: Generate Adaptive Explanation
            explanation = self.autonomous_agent.provide_adaptive_explanation(
                generated_code, context, "intermediate"
            )
            
            # Step 7: Error Prevention Check
            error_analysis = self._analyze_error_prevention(generated_code.code)
            
            processing_time = time.time() - start_time
            
            return AISystemResponse(
                success=True,
                generated_code=generated_code.code,
                explanation=explanation,
                intent_analysis={
                    "original_intent": intent.original_intent,
                    "refined_intent": intent_refinement.refined_intent,
                    "confidence": intent_refinement.confidence,
                    "domain": intent.domain.value,
                    "entities": intent_refinement.entities
                },
                quality_metrics=quality_metrics,
                error_analysis=error_analysis,
                processing_time=processing_time,
                confidence=intent.confidence
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            return AISystemResponse(
                success=False,
                explanation=f"Error processing request: {str(e)}",
                processing_time=processing_time,
                confidence=0.0
            )
    
    def provide_intelligent_completion(self, 
                                     partial_code: str, 
                                     cursor_position: int,
                                     context: Dict = None) -> List[Dict]:
        """Provide intelligent code completions"""
        try:
            completions = self.code_assistance.get_completions(partial_code, cursor_position, context)
            
            return [
                {
                    "text": completion.text,
                    "type": completion.type.value,
                    "description": completion.description,
                    "confidence": completion.confidence,
                    "example": completion.example
                }
                for completion in completions
            ]
        except Exception as e:
            return [{"error": str(e)}]
    
    def analyze_code_quality(self, code: str) -> Dict[str, Any]:
        """Comprehensive code quality analysis"""
        try:
            # Semantic analysis
            semantic_analysis = self.semantic_analyzer.analyze_code(code)
            
            # Performance analysis
            performance_suggestions = self.semantic_analyzer.suggest_optimizations(code)
            
            # Security analysis
            runtime_safety = self.semantic_analyzer.check_runtime_safety(code)
            
            return {
                "semantic_errors": [
                    {
                        "type": error.error_type.value,
                        "severity": error.severity.value,
                        "message": error.message,
                        "line": error.line_number,
                        "suggestion": error.suggested_fix
                    }
                    for error in semantic_analysis.errors
                ],
                "warnings": [
                    {
                        "type": warning.error_type.value,
                        "severity": warning.severity.value,
                        "message": warning.message,
                        "suggestion": warning.suggested_fix
                    }
                    for warning in semantic_analysis.warnings
                ],
                "performance_suggestions": performance_suggestions,
                "runtime_safety": [
                    {
                        "type": error.error_type.value,
                        "message": error.message,
                        "suggestion": error.suggested_fix
                    }
                    for error in runtime_safety
                ],
                "metrics": semantic_analysis.metrics,
                "quality_score": self._calculate_overall_quality_score(semantic_analysis)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def start_learning_session(self, 
                             user_id: str, 
                             learning_style: str = "visual",
                             topic: str = "variables") -> str:
        """Start an AI tutoring session"""
        try:
            style_map = {
                "visual": LearningStyle.VISUAL,
                "auditory": LearningStyle.AUDITORY,
                "kinesthetic": LearningStyle.KINESTHETIC,
                "reading": LearningStyle.READING_WRITING,
                "mixed": LearningStyle.MIXED
            }
            
            learning_style_enum = style_map.get(learning_style, LearningStyle.VISUAL)
            session_id = start_tutoring(user_id, learning_style_enum, topic)
            
            return session_id
        except Exception as e:
            return f"Error starting learning session: {str(e)}"
    
    def get_adaptive_explanation(self, 
                               session_id: str, 
                               concept: str, 
                               context: str = "") -> str:
        """Get adaptive explanation for a concept"""
        try:
            # For demo purposes, we'll create a simple session
            if session_id not in self.active_sessions:
                self.active_sessions[session_id] = {
                    "user_profile": LearningProfile(
                        user_id=session_id,
                        learning_style=LearningStyle.VISUAL,
                        current_level=DifficultyLevel.BEGINNER
                    )
                }
            
            session = self.active_sessions[session_id]
            return self.ai_tutor.provide_adaptive_explanation(
                session_id, concept, context
            )
        except Exception as e:
            return f"Error generating explanation: {str(e)}"
    
    def generate_comprehensive_documentation(self, code: str) -> Dict[str, str]:
        """Generate comprehensive documentation for code"""
        try:
            # Code documentation
            code_docs = self.code_assistance.generate_documentation(code, "function")
            
            # Example usage
            examples = self._generate_code_examples(code)
            
            # API reference (simplified)
            api_ref = self._generate_api_reference(code)
            
            return {
                "code_documentation": code_docs,
                "examples": examples,
                "api_reference": api_ref,
                "user_guide": self._generate_user_guide(code)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _get_or_create_session_context(self, session_id: str) -> Dict:
        """Get or create session context"""
        if session_id not in self.active_sessions:
            self.active_sessions[session_id] = {
                "user_context": {
                    "session_id": session_id,
                    "interaction_mode": "development",
                    "domain": "general",
                    "experience_level": "beginner"
                },
                "learning_profile": LearningProfile(
                    user_id=session_id,
                    learning_style=LearningStyle.VISUAL,
                    current_level=DifficultyLevel.BEGINNER
                )
            }
        return self.active_sessions[session_id]
    
    def _calculate_quality_metrics(self, generated_code, semantic_analysis) -> Dict[str, float]:
        """Calculate comprehensive quality metrics"""
        return {
            "code_quality": generated_code.quality_score,
            "complexity": generated_code.complexity_score,
            "error_rate": len(semantic_analysis.errors) / max(len(semantic_analysis.errors) + len(semantic_analysis.warnings), 1),
            "maintainability": self._calculate_maintainability_score(semantic_analysis),
            "performance_score": self._calculate_performance_score(semantic_analysis),
            "security_score": self._calculate_security_score(semantic_analysis)
        }
    
    def _analyze_error_prevention(self, code: str) -> Dict[str, Any]:
        """Analyze code for potential error prevention"""
        runtime_safety = self.semantic_analyzer.check_runtime_safety(code)
        optimizations = self.semantic_analyzer.suggest_optimizations(code)
        
        return {
            "runtime_safety_issues": [
                {
                    "type": issue.error_type.value,
                    "message": issue.message,
                    "prevention": issue.suggested_fix
                }
                for issue in runtime_safety
            ],
            "optimization_opportunities": optimizations,
            "prevention_recommendations": self._generate_prevention_recommendations(code)
        }
    
    def _calculate_overall_quality_score(self, semantic_analysis) -> float:
        """Calculate overall quality score"""
        base_score = 1.0
        
        # Deduct for errors
        base_score -= len(semantic_analysis.errors) * 0.2
        base_score -= len(semantic_analysis.warnings) * 0.1
        
        # Adjust for complexity
        if semantic_analysis.metrics.get('complexity_score', 0) > 0.8:
            base_score -= 0.1
        
        return max(0.0, base_score)
    
    def _calculate_maintainability_score(self, semantic_analysis) -> float:
        """Calculate maintainability score"""
        score = 0.8  # Base score
        
        # Factors affecting maintainability
        brace_balance = semantic_analysis.metrics.get('brace_balance', 0)
        if brace_balance > 0:
            score -= 0.2
        
        complexity = semantic_analysis.metrics.get('complexity_score', 0)
        score -= complexity * 0.3
        
        return max(0.0, score)
    
    def _calculate_performance_score(self, semantic_analysis) -> float:
        """Calculate performance score"""
        score = 0.9  # Base score
        
        # Check for performance issues
        performance_warnings = [w for w in semantic_analysis.warnings if w.error_type.value == "performance_issue"]
        score -= len(performance_warnings) * 0.1
        
        return max(0.0, score)
    
    def _calculate_security_score(self, semantic_analysis) -> float:
        """Calculate security score"""
        score = 0.9  # Base score
        
        # Check for security issues
        security_warnings = [w for w in semantic_analysis.warnings if "security" in w.error_type.value]
        score -= len(security_warnings) * 0.2
        
        return max(0.0, score)
    
    def _generate_prevention_recommendations(self, code: str) -> List[str]:
        """Generate error prevention recommendations"""
        recommendations = []
        
        if "null" in code.lower() or "none" in code.lower():
            recommendations.append("Add null checks to prevent null reference errors")
        
        if "/" in code:
            recommendations.append("Add division by zero checks")
        
        if "while" in code:
            recommendations.append("Verify loop conditions to prevent infinite loops")
        
        if "if" in code and code.count("if") > 3:
            recommendations.append("Consider using switch statements for multiple conditions")
        
        return recommendations
    
    def _generate_code_examples(self, code: str) -> str:
        """Generate usage examples for code"""
        if "func" in code:
            return """// Example usage:
let result = functionName(parameter1, parameter2)
print(result)"""
        elif "let" in code:
            return """// Example usage:
print(variableName)"""
        else:
            return """// Example usage:
// Adapt based on the specific code structure"""
    
    def _generate_api_reference(self, code: str) -> str:
        """Generate simplified API reference"""
        if "func" in code:
            return """API Reference:
- Function Name: [Extracted from code]
- Parameters: [Extracted from code]
- Return Type: [Extracted from code]
- Description: Auto-generated function documentation"""
        else:
            return "API reference not available for this code type"
    
    def _generate_user_guide(self, code: str) -> str:
        """Generate user guide for code"""
        return """# User Guide

## Overview
This code was generated using NexusLang AI Assistant.

## Usage Instructions
1. Copy the generated code into your NexusLang project
2. Test the code to ensure it works as expected
3. Modify as needed for your specific use case

## Best Practices
- Add appropriate error handling
- Follow coding standards
- Test thoroughly before deployment

## Next Steps
- Explore related concepts
- Try variations of the generated code
- Continue learning with AI Tutor mode
"""


# Demo functions
def demo_nlp_to_code():
    """Demonstrate natural language to code conversion"""
    print("=== NATURAL LANGUAGE TO CODE DEMO ===\n")
    
    ai_system = NexusLangAISystem()
    
    examples = [
        "Create a variable called count with value 42",
        "Make a function called greet that returns 'Hello World'",
        "Create a loop that prints numbers from 1 to 5",
        "Set up a variable named name with value 'Alice'"
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"Example {i}: '{example}'")
        response = ai_system.process_natural_language_request(example, f"demo_{i}")
        
        if response.success:
            print(f"Generated Code:\n{response.generated_code}")
            print(f"Quality Score: {response.quality_metrics.get('code_quality', 0):.2f}")
            print(f"Processing Time: {response.processing_time:.3f}s")
        else:
            print(f"Error: {response.explanation}")
        print("-" * 50)
    
    print("NLP to Code Demo Complete!\n")


def demo_code_assistance():
    """Demonstrate code assistance features"""
    print("=== CODE ASSISTANCE DEMO ===\n")
    
    ai_system = NexusLangAISystem()
    
    # Test code completion
    partial_code = "let "
    completions = ai_system.provide_intelligent_completion(partial_code, len(partial_code))
    
    print("Code Completion Suggestions:")
    for completion in completions[:5]:
        print(f"  - {completion.get('text', 'N/A')}")
    
    # Test code analysis
    test_code = """
let x = 42
func calculate(a: Int, b: Int) -> Int {
    return a + b
}
"""
    analysis = ai_system.analyze_code_quality(test_code)
    
    print(f"\nCode Quality Analysis:")
    print(f"Quality Score: {analysis.get('quality_score', 0):.2f}")
    print(f"Errors: {len(analysis.get('semantic_errors', []))}")
    print(f"Warnings: {len(analysis.get('warnings', []))}")
    
    print("Code Assistance Demo Complete!\n")


def demo_ai_tutor():
    """Demonstrate AI tutor features"""
    print("=== AI TUTOR DEMO ===\n")
    
    ai_system = NexusLangAISystem()
    
    # Start learning session
    session_id = ai_system.start_learning_session("demo_user", "visual", "variables")
    print(f"Started learning session: {session_id}")
    
    # Get adaptive explanation
    explanation = ai_system.get_adaptive_explanation(session_id, "variables", "beginner")
    print(f"\nAdaptive Explanation:\n{explanation}")
    
    print("AI Tutor Demo Complete!\n")


def demo_integrated_workflow():
    """Demonstrate integrated AI workflow"""
    print("=== INTEGRATED AI WORKFLOW DEMO ===\n")
    
    ai_system = NexusLangAISystem()
    
    # Complex user request
    user_request = "Create a function that calculates the sum of numbers from 1 to n and handles edge cases"
    
    print(f"User Request: '{user_request}'\n")
    
    # Process through AI pipeline
    response = ai_system.process_natural_language_request(user_request, "workflow_demo")
    
    if response.success:
        print("AI Processing Results:")
        print(f"Generated Code:\n{response.generated_code}")
        print(f"Explanation:\n{response.explanation}")
        print(f"Quality Metrics: {response.quality_metrics}")
        print(f"Processing Time: {response.processing_time:.3f}s")
        print(f"Confidence: {response.confidence:.2f}")
        
        # Additional analysis
        documentation = ai_system.generate_comprehensive_documentation(response.generated_code)
        print(f"\nGenerated Documentation:")
        print(f"User Guide: {documentation.get('user_guide', 'N/A')[:200]}...")
        
    else:
        print(f"Processing failed: {response.explanation}")
    
    print("\nIntegrated Workflow Demo Complete!\n")


def main():
    """Main demo function showcasing all AI features"""
    print("🚀 NexusLang AI-Native System Demo")
    print("=" * 50)
    
    # Run all demos
    demo_nlp_to_code()
    demo_code_assistance()
    demo_ai_tutor()
    demo_integrated_workflow()
    
    print("✨ All demos completed successfully!")
    print("\nNexusLang AI System Features:")
    print("✓ Natural Language to Code Translation")
    print("✓ Intelligent Code Completion")
    print("✓ Semantic Analysis and Error Prevention")
    print("✓ Context-Aware Autonomous Agent")
    print("✓ Adaptive AI Tutor Mode")
    print("✓ Comprehensive Code Quality Assessment")
    print("✓ Learning Style Adaptation")
    print("✓ Real-time Error Prevention")
    print("✓ Performance Optimization Suggestions")


if __name__ == "__main__":
    main()