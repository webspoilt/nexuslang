"""
NexusLang AI Tutor Mode
Provides adaptive explanations, code learning support, and personalized education
"""

from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import json
import random


class LearningStyle(Enum):
    """User learning styles"""
    VISUAL = "visual"
    AUDITORY = "auditory"
    KINESTHETIC = "kinesthetic"
    READING_WRITING = "reading_writing"
    MIXED = "mixed"


class DifficultyLevel(Enum):
    """Difficulty levels for explanations and exercises"""
    BEGINNER = "beginner"
    ELEMENTARY = "elementary"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class ExerciseType(Enum):
    """Types of learning exercises"""
    EXPLAIN = "explain"
    CREATE = "create"
    DEBUG = "debug"
    REFACTOR = "refactor"
    OPTIMIZE = "optimize"
    QUIZ = "quiz"
    CHALLENGE = "challenge"


@dataclass
class LearningProfile:
    """User's learning profile and progress"""
    user_id: str
    learning_style: LearningStyle
    current_level: DifficultyLevel
    progress: Dict[str, float] = field(default_factory=dict)
    completed_exercises: List[str] = field(default_factory=list)
    struggle_areas: List[str] = field(default_factory=list)
    strength_areas: List[str] = field(default_factory=list)
    preferred_explanation_style: str = "step_by_step"
    session_data: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TutoringSession:
    """Represents a tutoring session"""
    session_id: str
    user_profile: LearningProfile
    current_topic: str
    current_exercise: Optional[Dict] = None
    interaction_history: List[Dict] = field(default_factory=list)
    adaptive_difficulty: DifficultyLevel = DifficultyLevel.BEGINNER
    hints_given: int = 0
    success_count: int = 0
    error_count: int = 0


@dataclass
class Exercise:
    """Learning exercise with metadata"""
    exercise_id: str
    title: str
    description: str
    instructions: str
    starter_code: str
    solution: str
    difficulty: DifficultyLevel
    concepts: List[str]
    hints: List[str]
    tests: List[str]
    estimated_time: int  # in minutes


class AITutor:
    """AI Tutor for NexusLang learning and instruction"""
    
    def __init__(self):
        self.tutoring_sessions: Dict[str, TutoringSession] = {}
        self.concept_explanations = self._initialize_concept_explanations()
        self.learning_exercises = self._initialize_learning_exercises()
        self.explanation_templates = self._initialize_explanation_templates()
        self.adaptive_algorithms = self._initialize_adaptive_algorithms()
    
    def start_tutoring_session(self, 
                             user_profile: LearningProfile, 
                             topic: str = "variables") -> str:
        """Start a new tutoring session"""
        session_id = f"session_{user_profile.user_id}_{len(self.tutoring_sessions)}"
        
        session = TutoringSession(
            session_id=session_id,
            user_profile=user_profile,
            current_topic=topic,
            adaptive_difficulty=user_profile.current_level
        )
        
        self.tutoring_sessions[session_id] = session
        return session_id
    
    def provide_adaptive_explanation(self, 
                                   session_id: str, 
                                   concept: str, 
                                   context: str = "") -> str:
        """Provide adaptive explanation based on user profile and context"""
        session = self._get_session(session_id)
        profile = session.user_profile
        
        # Get base explanation
        explanation = self._get_base_explanation(concept, profile.learning_style)
        
        # Adapt explanation based on learning style
        adapted_explanation = self._adapt_explanation_style(
            explanation, profile.learning_style, context
        )
        
        # Add personalization based on user progress
        adapted_explanation = self._personalize_explanation(
            adapted_explanation, profile, concept
        )
        
        # Add interactive elements if appropriate
        adapted_explanation = self._add_interactive_elements(
            adapted_explanation, profile.learning_style, session
        )
        
        return adapted_explanation
    
    def create_adaptive_exercise(self, 
                               session_id: str, 
                               concept: str, 
                               exercise_type: ExerciseType) -> Exercise:
        """Create an adaptive exercise based on user profile and progress"""
        session = self._get_session(session_id)
        profile = session.user_profile
        
        # Determine appropriate difficulty
        target_difficulty = self._determine_exercise_difficulty(
            profile, concept, session
        )
        
        # Select or generate exercise
        exercise = self._generate_exercise(
            concept, exercise_type, target_difficulty, profile
        )
        
        # Customize exercise for the user
        exercise = self._customize_exercise(exercise, profile)
        
        session.current_exercise = {
            "exercise_id": exercise.exercise_id,
            "concept": concept,
            "type": exercise_type.value,
            "start_time": self._get_current_time()
        }
        
        return exercise
    
    def evaluate_attempt(self, 
                        session_id: str, 
                        user_code: str, 
                        exercise_id: str) -> Dict[str, Any]:
        """Evaluate user's attempt and provide feedback"""
        session = self._get_session(session_id)
        exercise = self._find_exercise(exercise_id)
        
        # Analyze the attempt
        evaluation = self._analyze_attempt(user_code, exercise, session)
        
        # Provide feedback
        feedback = self._generate_feedback(evaluation, session, exercise)
        
        # Update progress
        self._update_user_progress(session, evaluation, exercise)
        
        # Determine next steps
        next_steps = self._determine_next_steps(evaluation, session, exercise)
        
        return {
            "evaluation": evaluation,
            "feedback": feedback,
            "next_steps": next_steps,
            "hints_remaining": max(0, len(exercise.hints) - session.hints_given)
        }
    
    def provide_hint(self, session_id: str) -> str:
        """Provide a contextual hint"""
        session = self._get_session(session_id)
        exercise = self._find_exercise(session.current_exercise["exercise_id"])
        
        if not exercise:
            return "No active exercise found."
        
        if session.hints_given >= len(exercise.hints):
            return "No more hints available. Try working through the problem step by step."
        
        hint = exercise.hints[session.hints_given]
        session.hints_given += 1
        
        return self._format_hint(hint, session.user_profile)
    
    def update_learning_style(self, 
                            session_id: str, 
                            observed_behavior: Dict[str, Any]) -> None:
        """Update user's learning style based on observed behavior"""
        session = self._get_session(session_id)
        profile = session.user_profile
        
        # Analyze behavior to detect learning style
        detected_style = self._detect_learning_style(observed_behavior)
        
        if detected_style != profile.learning_style:
            # Update learning style if confidence is high
            confidence = self._calculate_style_confidence(observed_behavior, detected_style)
            if confidence > 0.7:
                profile.learning_style = detected_style
                session.interaction_history.append({
                    "type": "learning_style_update",
                    "new_style": detected_style.value,
                    "confidence": confidence,
                    "timestamp": self._get_current_time()
                })
    
    def get_progress_report(self, session_id: str) -> Dict[str, Any]:
        """Get comprehensive progress report"""
        session = self._get_session(session_id)
        profile = session.user_profile
        
        # Calculate overall progress
        overall_progress = sum(profile.progress.values()) / max(len(profile.progress), 1)
        
        # Identify strengths and areas for improvement
        strengths = [concept for concept, score in profile.progress.items() if score > 0.8]
        struggles = [concept for concept, score in profile.progress.items() if score < 0.4]
        
        # Calculate session statistics
        session_stats = self._calculate_session_stats(session)
        
        return {
            "overall_progress": overall_progress,
            "current_level": profile.current_level.value,
            "learning_style": profile.learning_style.value,
            "concept_progress": profile.progress,
            "strength_areas": strengths,
            "struggle_areas": struggles,
            "completed_exercises": len(profile.completed_exercises),
            "session_statistics": session_stats,
            "recommendations": self._generate_learning_recommendations(profile, session)
        }
    
    def adapt_difficulty(self, session_id: str) -> None:
        """Adapt difficulty based on user performance"""
        session = self._get_session(session_id)
        profile = session.user_profile
        
        # Calculate performance metrics
        success_rate = session.success_count / max(session.success_count + session.error_count, 1)
        
        # Adapt difficulty
        if success_rate > 0.8 and session.error_count >= 3:
            # User is doing well, increase difficulty
            self._increase_difficulty(session, profile)
        elif success_rate < 0.4 and session.success_count >= 3:
            # User is struggling, decrease difficulty
            self._decrease_difficulty(session, profile)
        
        # Update adaptive difficulty
        session.adaptive_difficulty = profile.current_level
    
    def _get_session(self, session_id: str) -> TutoringSession:
        """Get tutoring session by ID"""
        if session_id not in self.tutoring_sessions:
            raise ValueError(f"Session {session_id} not found")
        return self.tutoring_sessions[session_id]
    
    def _get_base_explanation(self, concept: str, learning_style: LearningStyle) -> str:
        """Get base explanation for a concept"""
        return self.concept_explanations.get(
            concept, 
            self.concept_explanations.get("general", "No explanation available.")
        )
    
    def _adapt_explanation_style(self, 
                               explanation: str, 
                               learning_style: LearningStyle, 
                               context: str) -> str:
        """Adapt explanation based on learning style"""
        if learning_style == LearningStyle.VISUAL:
            return self._add_visual_elements(explanation, context)
        elif learning_style == LearningStyle.AUDITORY:
            return self._add_auditory_elements(explanation)
        elif learning_style == LearningStyle.KINESTHETIC:
            return self._add_kinesthetic_elements(explanation, context)
        elif learning_style == LearningStyle.READING_WRITING:
            return self._add_textual_elements(explanation)
        else:
            return explanation
    
    def _add_visual_elements(self, explanation: str, context: str) -> str:
        """Add visual elements to explanation"""
        visual_prefix = "🎯 **Visual Learning:** "
        
        # Add visual cues
        if "variable" in explanation.lower():
            explanation += "\n\n*Think of variables as labeled boxes that hold values.*"
        elif "function" in explanation.lower():
            explanation += "\n\n*Think of functions as machines: input goes in, output comes out.*"
        elif "loop" in explanation.lower():
            explanation += "\n\n*Think of loops as repeated actions, like doing jumping jacks.*"
        
        return visual_prefix + explanation
    
    def _add_auditory_elements(self, explanation: str) -> str:
        """Add auditory elements to explanation"""
        audio_prefix = "🔊 **Audio Learning:** "
        explanation += "\n\n*Read this explanation out loud to reinforce learning.*"
        return audio_prefix + explanation
    
    def _add_kinesthetic_elements(self, explanation: str, context: str) -> str:
        """Add kinesthetic elements to explanation"""
        kinesthetic_prefix = "✋ **Hands-on Learning:** "
        explanation += "\n\n*Try typing this code yourself and running it to see what happens.*"
        
        if context:
            explanation += f"\n\n*Context: {context}*"
        
        return kinesthetic_prefix + explanation
    
    def _add_textual_elements(self, explanation: str) -> str:
        """Add textual elements to explanation"""
        text_prefix = "📝 **Reading/Writing Learning:** "
        explanation += "\n\n*Write down the key concepts and create your own examples.*"
        return text_prefix + explanation
    
    def _personalize_explanation(self, explanation: str, profile: LearningProfile, concept: str) -> str:
        """Personalize explanation based on user progress"""
        # Add progress indicator
        if concept in profile.progress:
            progress = profile.progress[concept]
            explanation += f"\n\n**Your Progress:** {progress:.0%} complete"
        
        # Add encouragement
        if concept in profile.struggle_areas:
            explanation += "\n\n*Don't worry - this concept takes practice! Keep going! 💪*"
        elif concept in profile.strength_areas:
            explanation += "\n\n*You're doing great! This is one of your strengths.* ⭐"
        
        return explanation
    
    def _add_interactive_elements(self, 
                                explanation: str, 
                                learning_style: LearningStyle, 
                                session: TutoringSession) -> str:
        """Add interactive elements to explanation"""
        # Add quick self-check questions
        explanation += "\n\n**Quick Check:** Can you explain this concept in your own words?"
        
        # Add practice suggestion
        if learning_style == LearningStyle.KINESTHETIC:
            explanation += "\n\n**Practice:** Try creating a simple example of this concept."
        else:
            explanation += "\n\n**Practice:** Think of a real-world example of this concept."
        
        return explanation
    
    def _determine_exercise_difficulty(self, 
                                     profile: LearningProfile, 
                                     concept: str, 
                                     session: TutoringSession) -> DifficultyLevel:
        """Determine appropriate exercise difficulty"""
        # Base difficulty on user level
        base_difficulty = profile.current_level
        
        # Adjust based on concept progress
        if concept in profile.progress:
            concept_score = profile.progress[concept]
            if concept_score < 0.3:
                return DifficultyLevel.BEGINNER
            elif concept_score < 0.6:
                return DifficultyLevel.ELEMENTARY
            elif concept_score < 0.8:
                return DifficultyLevel.INTERMEDIATE
            else:
                return DifficultyLevel.ADVANCED
        
        # Consider session performance
        if session.error_count > session.success_count * 2:
            return max(DifficultyLevel.BEGINNER, 
                      DifficultyLevel(base_difficulty.value - 1) if base_difficulty.value > 0 else DifficultyLevel.BEGINNER)
        
        return base_difficulty
    
    def _generate_exercise(self, 
                         concept: str, 
                         exercise_type: ExerciseType, 
                         difficulty: DifficultyLevel, 
                         profile: LearningProfile) -> Exercise:
        """Generate an exercise based on parameters"""
        # For now, return a predefined exercise
        exercise_templates = {
            "variables": {
                "create": Exercise(
                    exercise_id="var_001",
                    title="Create Your First Variable",
                    description="Learn to create and use variables",
                    instructions="Create a variable called 'count' with value 10",
                    starter_code="// Your code here\n",
                    solution="let count: Int = 10;",
                    difficulty=DifficultyLevel.BEGINNER,
                    concepts=["variables", "assignment"],
                    hints=[
                        "Start with the 'let' keyword",
                        "Follow with the variable name",
                        "Add type annotation if needed",
                        "Use the assignment operator"
                    ],
                    tests=["count should be 10", "count should be an integer"],
                    estimated_time=5
                )
            }
        }
        
        return exercise_templates.get(concept, {}).get("create", Exercise(
            exercise_id="gen_001",
            title="General Exercise",
            description="Practice the concept",
            instructions="Complete the task as described",
            starter_code="// Your code here\n",
            solution="// Solution here",
            difficulty=difficulty,
            concepts=[concept],
            hints=["Think step by step"],
            tests=["Check if the code works"],
            estimated_time=10
        ))
    
    def _customize_exercise(self, exercise: Exercise, profile: LearningProfile) -> Exercise:
        """Customize exercise for specific user"""
        # Add personalization
        exercise.description += f" (Adapted for {profile.learning_style.value} learners)"
        
        # Adjust hints based on learning style
        if profile.learning_style == LearningStyle.VISUAL:
            exercise.hints.append("Draw a diagram to visualize the solution")
        elif profile.learning_style == LearningStyle.KINESTHETIC:
            exercise.hints.append("Try running the code after each step")
        
        return exercise
    
    def _analyze_attempt(self, 
                        user_code: str, 
                        exercise: Exercise, 
                        session: TutoringSession) -> Dict[str, Any]:
        """Analyze user's coding attempt"""
        # Simple analysis - in a real implementation, this would be more sophisticated
        correct_solution = exercise.solution.strip()
        user_attempt = user_code.strip()
        
        # Check for exact match
        is_correct = correct_solution == user_attempt
        
        # Check for partial correctness
        partial_score = self._calculate_partial_score(user_code, exercise)
        
        # Identify issues
        issues = []
        if not is_correct:
            if "let" not in user_code and "var" not in user_code:
                issues.append("Missing variable declaration")
            if "=" not in user_code:
                issues.append("Missing assignment operator")
        
        return {
            "is_correct": is_correct,
            "partial_score": partial_score,
            "issues": issues,
            "attempt_length": len(user_code),
            "syntax_check": self._check_syntax(user_code)
        }
    
    def _calculate_partial_score(self, user_code: str, exercise: Exercise) -> float:
        """Calculate partial score for incomplete solutions"""
        score = 0.0
        
        if "let" in user_code or "var" in user_code:
            score += 0.3
        
        if "=" in user_code:
            score += 0.3
        
        # Check for variable name if mentioned in exercise
        if exercise.title.lower().count("variable") > 0:
            if any(name in user_code for name in ["count", "x", "y", "z"]):
                score += 0.2
        
        # Check for value if mentioned in exercise
        if "10" in exercise.solution and "10" in user_code:
            score += 0.2
        
        return min(score, 1.0)
    
    def _check_syntax(self, code: str) -> Dict[str, Any]:
        """Check basic syntax"""
        issues = []
        
        # Check for balanced braces
        if code.count('{') != code.count('}'):
            issues.append("Unbalanced braces")
        
        # Check for semicolons (basic check)
        if not code.strip().endswith(';') and len(code.strip()) > 0:
            issues.append("Missing semicolon")
        
        return {
            "is_valid": len(issues) == 0,
            "issues": issues
        }
    
    def _generate_feedback(self, 
                          evaluation: Dict[str, Any], 
                          session: TutoringSession, 
                          exercise: Exercise) -> str:
        """Generate personalized feedback"""
        profile = session.user_profile
        
        if evaluation["is_correct"]:
            feedback = "🎉 Excellent work! You got it right!\n\n"
            
            if profile.learning_style == LearningStyle.VISUAL:
                feedback += "Your understanding of the visual concept is clear."
            elif profile.learning_style == LearningStyle.KINESTHETIC:
                feedback += "Great job putting the concepts into practice!"
            
            session.success_count += 1
            
        elif evaluation["partial_score"] > 0.5:
            feedback = "👍 Good progress! You're on the right track.\n\n"
            feedback += "Here are some areas to work on:\n"
            for issue in evaluation["issues"]:
                feedback += f"- {issue}\n"
            
            feedback += "\nKeep going - you're learning! 💪"
            
        else:
            feedback = "🤔 Let's work through this together.\n\n"
            feedback += "Consider these hints:\n"
            if profile.learning_style == LearningStyle.VISUAL:
                feedback += "- Draw out what the code should do\n"
            elif profile.learning_style == LearningStyle.KINESTHETIC:
                feedback += "- Try each step one at a time\n"
            
            session.error_count += 1
        
        return feedback
    
    def _update_user_progress(self, 
                            session: TutoringSession, 
                            evaluation: Dict[str, Any], 
                            exercise: Exercise) -> None:
        """Update user progress based on attempt"""
        profile = session.user_profile
        
        # Update concept progress
        for concept in exercise.concepts:
            if concept not in profile.progress:
                profile.progress[concept] = 0.0
            
            # Adjust progress based on performance
            if evaluation["is_correct"]:
                profile.progress[concept] = min(1.0, profile.progress[concept] + 0.2)
                if concept not in profile.strength_areas and profile.progress[concept] > 0.8:
                    profile.strength_areas.append(concept)
            else:
                profile.progress[concept] = max(0.0, profile.progress[concept] - 0.1)
                if concept not in profile.struggle_areas and profile.progress[concept] < 0.4:
                    profile.struggle_areas.append(concept)
        
        # Mark exercise as completed if successful or partially successful
        if evaluation["is_correct"] or evaluation["partial_score"] > 0.3:
            if exercise.exercise_id not in profile.completed_exercises:
                profile.completed_exercises.append(exercise.exercise_id)
        
        # Add to interaction history
        session.interaction_history.append({
            "type": "exercise_attempt",
            "exercise_id": exercise.exercise_id,
            "result": evaluation,
            "timestamp": self._get_current_time()
        })
    
    def _determine_next_steps(self, 
                            evaluation: Dict[str, Any], 
                            session: TutoringSession, 
                            exercise: Exercise) -> List[str]:
        """Determine appropriate next steps"""
        steps = []
        
        if evaluation["is_correct"]:
            steps.append("Great job! You're ready for the next concept.")
            steps.append("Try creating a slightly more complex example.")
        else:
            steps.append("Review the concept explanation again.")
            steps.append("Use the hint system if you need help.")
            steps.append("Practice with similar problems.")
        
        return steps
    
    def _format_hint(self, hint: str, profile: LearningProfile) -> str:
        """Format hint based on learning style"""
        if profile.learning_style == LearningStyle.VISUAL:
            return f"💡 Visual Hint: {hint}"
        elif profile.learning_style == LearningStyle.KINESTHETIC:
            return f"🖐️ Hands-on Hint: {hint}"
        else:
            return f"💡 Hint: {hint}"
    
    def _detect_learning_style(self, behavior: Dict[str, Any]) -> LearningStyle:
        """Detect learning style from user behavior"""
        # Simple heuristic-based detection
        if behavior.get("prefers_visual", False):
            return LearningStyle.VISUAL
        elif behavior.get("prefers_audio", False):
            return LearningStyle.AUDITORY
        elif behavior.get("prefers_hands_on", False):
            return LearningStyle.KINESTHETIC
        elif behavior.get("prefers_reading", False):
            return LearningStyle.READING_WRITING
        else:
            return LearningStyle.MIXED
    
    def _calculate_style_confidence(self, behavior: Dict[str, Any], style: LearningStyle) -> float:
        """Calculate confidence in learning style detection"""
        # Simple confidence calculation
        confidence = 0.0
        
        if style == LearningStyle.VISUAL and behavior.get("prefers_visual", False):
            confidence += 0.4
        elif style == LearningStyle.AUDITORY and behavior.get("prefers_audio", False):
            confidence += 0.4
        elif style == LearningStyle.KINESTHETIC and behavior.get("prefers_hands_on", False):
            confidence += 0.4
        elif style == LearningStyle.READING_WRITING and behavior.get("prefers_reading", False):
            confidence += 0.4
        
        # Add behavioral indicators
        if behavior.get("asks_visual_questions", False):
            confidence += 0.3
        if behavior.get("asks_tactile_questions", False):
            confidence += 0.3
        
        return min(confidence, 1.0)
    
    def _find_exercise(self, exercise_id: str) -> Optional[Exercise]:
        """Find exercise by ID"""
        for concept_exercises in self.learning_exercises.values():
            for exercise in concept_exercises:
                if exercise.exercise_id == exercise_id:
                    return exercise
        return None
    
    def _calculate_session_stats(self, session: TutoringSession) -> Dict[str, Any]:
        """Calculate session statistics"""
        return {
            "duration_minutes": len(session.interaction_history),
            "success_rate": session.success_count / max(session.success_count + session.error_count, 1),
            "hints_used": session.hints_given,
            "topics_covered": len(set(item.get("type") for item in session.interaction_history))
        }
    
    def _generate_learning_recommendations(self, 
                                         profile: LearningProfile, 
                                         session: TutoringSession) -> List[str]:
        """Generate learning recommendations"""
        recommendations = []
        
        # Based on progress
        if len(profile.struggle_areas) > 0:
            recommendations.append(f"Focus on: {', '.join(profile.struggle_areas[:2])}")
        
        # Based on learning style
        if profile.learning_style == LearningStyle.VISUAL:
            recommendations.append("Use diagrams and visual representations to learn")
        elif profile.learning_style == LearningStyle.KINESTHETIC:
            recommendations.append("Practice by writing and running code hands-on")
        
        # Based on current level
        if profile.current_level == DifficultyLevel.BEGINNER:
            recommendations.append("Master the basics before moving to advanced concepts")
        
        return recommendations
    
    def _increase_difficulty(self, session: TutoringSession, profile: LearningProfile) -> None:
        """Increase difficulty for high-performing user"""
        current_level = profile.current_level
        if current_level.value < len(DifficultyLevel) - 1:
            profile.current_level = DifficultyLevel(current_level.value + 1)
    
    def _decrease_difficulty(self, session: TutoringSession, profile: LearningProfile) -> None:
        """Decrease difficulty for struggling user"""
        current_level = profile.current_level
        if current_level.value > 0:
            profile.current_level = DifficultyLevel(current_level.value - 1)
    
    def _get_current_time(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def _initialize_concept_explanations(self) -> Dict[str, str]:
        """Initialize concept explanations"""
        return {
            "variables": """
Variables are containers that store data values. In NexusLang, you use 'let' 
to create constants or 'var' to create mutable variables.

Example: let count: Int = 42;
This creates a variable named 'count' of type Int with value 42.
            """,
            "functions": """
Functions are reusable blocks of code that perform specific tasks. They can 
take inputs (parameters) and return outputs.

Example: func add(a: Int, b: Int) -> Int { return a + b }
This function takes two integers and returns their sum.
            """,
            "loops": """
Loops allow you to repeat code multiple times. The 'for' loop iterates over 
collections, while 'while' loops continue while a condition is true.

Example: for item in items { print(item) }
This prints each item in a collection.
            """,
            "conditionals": """
Conditionals allow your code to make decisions. Use 'if' to execute code 
when a condition is true, 'else' for alternative actions.

Example: if x > 0 { print("positive") } else { print("negative") }
            """,
            "general": """
Let's learn programming concepts step by step. I'll adapt my explanations 
to help you understand better based on your learning style.
            """
        }
    
    def _initialize_learning_exercises(self) -> Dict[str, List[Exercise]]:
        """Initialize learning exercises database"""
        # This would be expanded with a comprehensive exercise database
        return {
            "variables": [
                Exercise(
                    exercise_id="var_001",
                    title="Create Your First Variable",
                    description="Learn basic variable creation",
                    instructions="Create a variable called 'count' with value 10",
                    starter_code="// Your code here\n",
                    solution="let count: Int = 10;",
                    difficulty=DifficultyLevel.BEGINNER,
                    concepts=["variables", "assignment"],
                    hints=["Start with 'let'", "Add variable name", "Specify type", "Assign value"],
                    tests=["count exists", "count equals 10"],
                    estimated_time=5
                )
            ]
        }
    
    def _initialize_explanation_templates(self) -> Dict[str, str]:
        """Initialize explanation templates"""
        return {
            "step_by_step": "Let me break this down into steps:",
            "analogy": "Think of this like:",
            "example_first": "Here's an example:",
            "interactive": "Let's try this together:"
        }
    
    def _initialize_adaptive_algorithms(self) -> Dict[str, Any]:
        """Initialize adaptive learning algorithms"""
        return {
            "difficulty_adjustment": {
                "success_threshold": 0.8,
                "failure_threshold": 0.4,
                "adjustment_rate": 0.2
            },
            "style_detection": {
                "visual_indicators": ["prefers_visual", "draws_diagrams"],
                "kinesthetic_indicators": ["prefers_hands_on", "asks_practical_questions"],
                "auditory_indicators": ["asks_audio_questions", "prefers_verbal_explanations"]
            }
        }


# Convenience functions
def create_learning_profile(user_id: str, learning_style: LearningStyle) -> LearningProfile:
    """Create a new learning profile"""
    return LearningProfile(
        user_id=user_id,
        learning_style=learning_style,
        current_level=DifficultyLevel.BEGINNER
    )


def start_tutoring(user_id: str, learning_style: LearningStyle, topic: str = "variables") -> str:
    """Start a new tutoring session"""
    tutor = AITutor()
    profile = create_learning_profile(user_id, learning_style)
    return tutor.start_tutoring_session(profile, topic)


def demo_ai_tutor():
    """Demonstrate AI Tutor capabilities"""
    print("=== AI TUTOR DEMO ===\n")
    
    tutor = AITutor()
    
    # Create a learning profile
    profile = LearningProfile(
        user_id="demo_user",
        learning_style=LearningStyle.VISUAL,
        current_level=DifficultyLevel.BEGINNER
    )
    
    # Start tutoring session
    session_id = tutor.start_tutoring_session(profile, "variables")
    print(f"Started tutoring session: {session_id}")
    
    # Get adaptive explanation
    explanation = tutor.provide_adaptive_explanation(session_id, "variables", "beginner programmer")
    print(f"\nAdaptive Explanation:\n{explanation}")
    
    # Create exercise
    exercise = tutor.create_adaptive_exercise(session_id, "variables", ExerciseType.CREATE)
    print(f"\nGenerated Exercise:\nTitle: {exercise.title}\nInstructions: {exercise.instructions}")
    
    # Simulate user attempt
    user_attempt = "let count = 10"
    evaluation = tutor.evaluate_attempt(session_id, user_attempt, exercise.exercise_id)
    print(f"\nEvaluation:\n{evaluation['feedback']}")
    
    # Get progress report
    progress = tutor.get_progress_report(session_id)
    print(f"\nProgress Report:\nOverall Progress: {progress['overall_progress']:.0%}")
    
    print("\n" + "="*50)


if __name__ == "__main__":
    demo_ai_tutor()