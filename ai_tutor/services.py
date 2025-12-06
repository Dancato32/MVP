import os
import json

import google.generativeai as genai
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
import re
import random

class GeminiAIService:
    def __init__(self):
        """Initialize Gemini AI service with graceful fallback"""
        api_key = getattr(settings, 'GEMINI_API_KEY', os.getenv('GEMINI_API_KEY'))
        
        # Check if API key is configured
        if not api_key or api_key == 'YOUR_GEMINI_API_KEY':
            print("⚠️ WARNING: GEMINI_API_KEY not configured. Using mock mode.")
            self.mock_mode = True
            self.model = None
            return
        
        try:
            genai.configure(api_key=api_key)
            # Use a model that exists - from your available models list
            self.model = genai.GenerativeModel('models/gemini-2.0-flash')  # ✅ This model exists
            
            self.mock_mode = False
            print("✅ Gemini AI Service initialized successfully!")
            
        except Exception as e:
            print(f"❌ Error initializing Gemini: {e}")
            self.mock_mode = True
            self.model = None
    
    def generate_assignment(self, topic, subject, difficulty='medium', num_questions=5, student_level='primary'):
        """Generate an AI-powered assignment"""
        
        if self.mock_mode:
            return self._generate_mock_assignment(topic, subject, difficulty, num_questions, student_level)
        
        prompt = f"""
        ACT AS: An expert educational content creator for {student_level} level students.
        
        TASK: Create an engaging educational assignment on the topic: "{topic}" in subject: "{subject}".
        
        REQUIREMENTS:
        1. Difficulty level: {difficulty}
        2. Number of questions: {num_questions}
        3. Include a mix of question types (multiple choice, short answer, matching)
        4. Each question should test different aspects of the topic
        5. Make it age-appropriate and engaging
        
        OUTPUT FORMAT - STRICT JSON:
        {{
            "assignment_title": "Creative title for the assignment",
            "instructions": "Clear, step-by-step instructions for students",
            "learning_objectives": ["List of 3-5 learning objectives"],
            "questions": [
                {{
                    "id": 1,
                    "type": "multiple_choice|short_answer|true_false|matching",
                    "question_text": "The actual question",
                    "options": ["A", "B", "C", "D"] (only for multiple_choice),
                    "correct_answer": "The correct answer",
                    "explanation": "Detailed explanation of why this is correct",
                    "points": 10,
                    "difficulty": "{difficulty}",
                    "hints": ["Hint 1", "Hint 2"] (optional)
                }}
            ],
            "total_points": 100,
            "estimated_time_minutes": 30,
            "key_concepts": ["List of key concepts covered"],
            "success_criteria": "What students should achieve"
        }}
        
        IMPORTANT: Return ONLY the JSON, no additional text.
        """
        
        try:
            # Check cache first
            cache_key = f"assignment_{topic}_{subject}_{difficulty}_{num_questions}"
            cached = cache.get(cache_key)
            if cached:
                return cached
            
            response = self.model.generate_content(prompt)
            result = self._parse_json_response(response.text)
            
            # Cache for 1 hour
            cache.set(cache_key, result, 3600)
            
            return result
            
        except Exception as e:
            print(f"Error generating assignment: {e}")
            return self._generate_mock_assignment(topic, subject, difficulty, num_questions, student_level)
    
    def grade_submission(self, assignment_data, student_answers):
        """Grade a student's submission using AI"""
        
        if self.mock_mode:
            return self._get_mock_grading(assignment_data, student_answers)
        
        prompt = f"""
        ACT AS: An experienced teacher grading student work.
        
        ASSIGNMENT: {json.dumps(assignment_data, indent=2)}
        
        STUDENT ANSWERS: {json.dumps(student_answers, indent=2)}
        
        TASK: Grade each answer and provide detailed, constructive feedback.
        
        GRADING CRITERIA:
        1. Accuracy (is the answer correct?)
        2. Completeness (did they answer all parts?)
        3. Understanding (do they show understanding of the concept?)
        
        OUTPUT FORMAT - STRICT JSON:
        {{
            "overall_score": 85,
            "total_possible": 100,
            "percentage": 85.0,
            "grade": "B+",
            "question_feedback": [
                {{
                    "question_id": 1,
                    "student_answer": "What the student wrote",
                    "is_correct": true|false,
                    "score_awarded": 8,
                    "points_possible": 10,
                    "feedback": "Specific feedback on this answer",
                    "correct_answer": "The correct answer",
                    "explanation": "Why this is correct"
                }}
            ],
            "overall_feedback": "Overall comments on performance",
            "strengths": ["List 2-3 strengths"],
            "areas_for_improvement": ["List 2-3 areas to work on"],
            "recommendations": [
                {{
                    "action": "What to do",
                    "resource": "Recommended resource",
                    "priority": "high|medium|low"
                }}
            ],
            "next_steps": "What to study next"
        }}
        
        IMPORTANT: Be encouraging but honest. Focus on learning, not just scores.
        Return ONLY the JSON, no additional text.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return self._parse_json_response(response.text)
        except Exception as e:
            print(f"Error grading submission: {e}")
            return self._get_mock_grading(assignment_data, student_answers)
    
    def explain_concept(self, concept, student_level='primary', previous_knowledge=None):
        """Explain a concept in simple terms"""
        
        if self.mock_mode:
            return self._get_mock_explanation(concept, student_level)
        
        prompt = f"""
        ACT AS: A friendly, patient tutor for {student_level} students.
        
        CONCEPT TO EXPLAIN: {concept}
        
        TASK: Explain this concept in simple, engaging terms that a {student_level} student can understand.
        
        INCLUDE:
        1. Simple definition
        2. Real-world example
        3. Step-by-step explanation
        4. Common mistakes to avoid
        5. Practice question with answer
        
        FORMAT:
        {{
            "simple_definition": "One sentence definition",
            "detailed_explanation": "Step-by-step explanation",
            "analogy": "Helpful analogy",
            "real_world_example": "Practical example",
            "common_mistakes": ["Mistake 1", "Mistake 2"],
            "tips": ["Tip 1", "Tip 2"],
            "practice_question": {{
                "question": "Simple practice question",
                "answer": "Answer",
                "explanation": "Why this is the answer"
            }},
            "related_concepts": ["List of related topics"]
        }}
        
        IMPORTANT: Use simple language. Avoid jargon. Make it fun!
        """
        
        try:
            response = self.model.generate_content(prompt)
            return self._parse_json_response(response.text)
        except Exception as e:
            print(f"Error explaining concept: {e}")
            return self._get_mock_explanation(concept, student_level)
    
    def chat_with_tutor(self, messages, context=None):
        """Chat with AI tutor"""
        
        if self.mock_mode:
            return self.get_mock_chat_response(messages, context)
        
        system_prompt = """You are NEXA AI, a friendly, patient, and encouraging AI tutor for students.
        Your role is to help students learn, not just give answers.
        
        GUIDELINES:
        1. Be supportive and positive
        2. Ask guiding questions instead of giving direct answers
        3. Break down complex concepts
        4. Provide examples and analogies
        5. Encourage critical thinking
        6. Adapt to the student's level
        
        NEVER:
        - Give complete answers to homework
        - Use complex jargon without explanation
        - Discourage or criticize
        
        ALWAYS:
        - Praise effort, not just correctness
        - Suggest next steps for learning
        - Relate concepts to real life
        
        Current context: {context}
        """
        
        try:
            # Prepare conversation
            conversation = [
                {"role": "user", "parts": [system_prompt.format(context=context or "General learning")]}
            ]
            
            # Add message history (last 10 messages)
            for msg in messages[-10:]:
                conversation.append({"role": msg['role'], "parts": [msg['content']]})
            
            response = self.model.generate_content(conversation)
            return response.text
            
        except Exception as e:
            print(f"Error in chat_with_tutor: {e}")
            return self.get_mock_chat_response(messages, context)
    
    # MOCK METHODS
    
    def _generate_mock_assignment(self, topic, subject, difficulty, num_questions, student_level):
        """Generate mock assignment"""
        questions = []
        for i in range(1, int(num_questions) + 1):
            question_type = random.choice(['multiple_choice', 'short_answer', 'true_false'])
            
            if question_type == 'multiple_choice':
                question = {
                    "id": i,
                    "type": "multiple_choice",
                    "question_text": f"What is an important fact about {topic}?",
                    "options": [
                        f"Option A about {topic}",
                        f"Option B about {topic}",
                        f"Option C about {topic}",
                        f"Option D about {topic}"
                    ],
                    "correct_answer": "B",
                    "explanation": f"This is the correct answer because it best describes {topic}.",
                    "points": 20,
                    "difficulty": difficulty,
                    "hints": [f"Think about the main features of {topic}", f"Consider what makes {topic} unique"]
                }
            elif question_type == 'short_answer':
                question = {
                    "id": i,
                    "type": "short_answer",
                    "question_text": f"Explain in your own words what {topic} is.",
                    "correct_answer": f"{topic} is an important concept in {subject} that involves...",
                    "explanation": f"A good answer would describe the key aspects of {topic}.",
                    "points": 25,
                    "difficulty": difficulty
                }
            else:
                question = {
                    "id": i,
                    "type": "true_false",
                    "question_text": f"{topic} is always the same as other similar concepts.",
                    "correct_answer": "False",
                    "explanation": f"{topic} has unique characteristics that make it different.",
                    "points": 15,
                    "difficulty": difficulty
                }
            questions.append(question)
        
        return {
            "assignment_title": f"{difficulty.title()} Assignment: {topic}",
            "instructions": f"Complete all {num_questions} questions about {topic}. Read each question carefully and answer to the best of your ability.",
            "learning_objectives": [
                f"Understand the basic concepts of {topic}",
                f"Apply knowledge of {topic} to solve problems",
                f"Identify key features of {topic}"
            ],
            "questions": questions,
            "total_points": sum(q['points'] for q in questions),
            "estimated_time_minutes": 30,
            "key_concepts": [topic, subject, difficulty],
            "success_criteria": f"Score at least 70% on this assignment",
            "is_mock": True,
            "note": "⚠️ Get a Gemini API key for real AI-generated assignments!"
        }
    
    def _get_mock_grading(self, assignment_data, student_answers):
        """Simple mock grading"""
        total_score = random.randint(60, 95)
        return {
            "overall_score": total_score,
            "total_possible": 100,
            "percentage": total_score,
            "grade": self._calculate_grade(total_score),
            "overall_feedback": "Good effort! Keep practicing to improve your understanding.",
            "strengths": ["Good attempt at most questions", "Clear writing where applicable"],
            "areas_for_improvement": ["Review the main concepts", "Practice more similar questions"],
            "recommendations": [
                {
                    "action": "Review the topic",
                    "resource": f"Textbook chapter on {assignment_data.get('topic', 'the subject')}",
                    "priority": "medium"
                }
            ],
            "is_mock": True
        }
    
    def _get_mock_explanation(self, concept, student_level):
        """Mock explanation"""
        return {
            "simple_definition": f"{concept} is an important concept to understand.",
            "detailed_explanation": f"Let me explain {concept} step by step. This concept involves several key ideas that build upon each other.",
            "analogy": f"Understanding {concept} is like learning to ride a bicycle - it seems hard at first but gets easier with practice.",
            "real_world_example": f"You can see {concept} in action when...",
            "common_mistakes": [f"Confusing {concept} with similar ideas", f"Not practicing enough examples"],
            "tips": [f"Start with simple examples", f"Practice regularly", f"Ask for help when stuck"],
            "practice_question": {
                "question": f"What is one key feature of {concept}?",
                "answer": f"A key feature of {concept} is...",
                "explanation": f"This is important because..."
            },
            "is_mock": True
        }
    
    def get_mock_chat_response(self, messages, context=None):
        """Generate mock chat responses"""
        if not messages:
            return """👋 Hello! I'm Professor NEXA, your AI tutor! 
            
Currently running in demo mode. To get real AI responses:

1. Get a free Gemini API key from: https://makersuite.google.com/app/apikey
2. Add it to your `.env` file as: GEMINI_API_KEY=your_key_here
3. Restart the server

In the meantime, I can help you with practice questions and explanations!"""
        
        last_message = messages[-1]['content'].lower() if messages else ""
        
        # Simple response logic
        if 'hello' in last_message or 'hi' in last_message:
            return "Hello! How can I help you learn today? Remember, I'm in demo mode - get an API key for full AI features!"
        elif 'math' in last_message:
            return "Math is a great subject! I can help explain concepts like algebra, geometry, or calculus. What specific topic are you working on?"
        elif 'science' in last_message:
            return "Science is fascinating! Whether it's biology, chemistry, or physics, I can break down complex concepts into simple explanations."
        elif 'help' in last_message:
            return "I'm here to help! Try asking me to explain a concept, create a practice assignment, or help with homework questions."
        else:
            responses = [
                "That's an interesting question! In demo mode, I can guide you through learning strategies.",
                "I'd love to help you with that! For detailed AI explanations, you'll need to add a Gemini API key.",
                "Great question! Let me think about how to explain this in simple terms...",
                "Learning is a journey! What specific aspect would you like to explore further?"
            ]
            return random.choice(responses)
    
    # HELPER METHODS
    
    def _parse_json_response(self, text):
        """Extract JSON from AI response"""
        try:
            # Try to parse directly first
            return json.loads(text)
        except json.JSONDecodeError:
            # Try to extract JSON from text
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except:
                    pass
            
            # If all else fails, return error structure
            return {
                "error": "Failed to parse AI response",
                "raw_response": text[:200] + "..." if len(text) > 200 else text,
                "is_parse_error": True
            }
    
    def _calculate_grade(self, percentage):
        """Calculate letter grade from percentage"""
        if percentage >= 90:
            return "A"
        elif percentage >= 80:
            return "B"
        elif percentage >= 70:
            return "C"
        elif percentage >= 60:
            return "D"
        else:
            return "F"