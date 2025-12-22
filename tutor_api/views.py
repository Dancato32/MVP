# tutor_api/views.py - COMPLETE WORKING VERSION
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
import sys
import os

print("\n" + "="*60)
print("🚀 AI TUTOR SYSTEM STARTING")
print("="*60)

# ========== AI IMPORT ==========
# Fix Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import AI tutor
try:
    from .services.ai_service import ai_tutor
    AI_AVAILABLE = True
    print("✅ AI Tutor imported successfully!")
    
    if ai_tutor.model:
        print("   Model: LOADED AND READY")
    else:
        print("   Model: NOT LOADED")
        
except ImportError as e:
    print(f"❌ Cannot import AI tutor: {e}")
    AI_AVAILABLE = False
    ai_tutor = None
except Exception as e:
    print(f"❌ Error: {e}")
    AI_AVAILABLE = False
    ai_tutor = None

# ========== PAGE VIEWS ==========
@login_required
def tutor_chat(request):
    return render(request, 'tutor_api/tutor_chat.html', {
        'title': 'AI Tutor Chat',
        'subjects': ['Mathematics', 'English', 'Science', 'History', 'Geography', 'ICT'],
        'ai_available': AI_AVAILABLE
    })

@login_required
def assignment_generator(request):
    return render(request, 'tutor_api/assignment_generator.html', {
        'title': 'AI Assignment Generator',
        'subjects': ['Mathematics', 'English', 'Science', 'Social Studies'],
        'difficulties': ['Easy', 'Medium', 'Hard']
    })

@login_required
def my_assignments(request):
    # Sample assignments
    assignments = [
        {
            'id': 1,
            'title': 'Math Practice - Algebra',
            'subject': 'Mathematics',
            'status': 'completed',
            'score': '85%',
            'date': 'Today'
        },
        {
            'id': 2,
            'title': 'Science Quiz',
            'subject': 'Science',
            'status': 'in_progress',
            'score': '--',
            'date': 'Yesterday'
        }
    ]
    
    return render(request, 'tutor_api/my_assignments.html', {
        'title': 'My Assignments',
        'assignments': assignments
    })

@login_required
def learning_analytics(request):
    return render(request, 'tutor_api/learning_analytics.html', {
        'title': 'Learning Analytics',
        'analytics': {
            'total_questions': 75,
            'accuracy': 80,
            'strengths': ['Algebra', 'Reading'],
            'weaknesses': ['Geometry', 'Grammar']
        }
    })

@login_required
def explain_concept(request):
    return render(request, 'tutor_api/explain_concept.html', {
        'title': 'Explain a Concept',
        'concepts': {
            'Math': ['Algebra', 'Geometry', 'Calculus'],
            'Science': ['Physics', 'Chemistry', 'Biology'],
            'English': ['Grammar', 'Essay Writing']
        }
    })

@login_required
def student_dashboard(request):
    return render(request, 'tutor_api/student_dashboard.html', {
        'title': 'Student Dashboard'
    })

def simple_chat(request):
    """Simple chat page (no login required for testing)"""
    return render(request, 'tutor_api/simple_chat.html', {
        'title': 'AI Tutor Test',
        'subjects': ['Math', 'Science', 'English']
    })

# ========== API ENDPOINTS ==========
@csrf_exempt
def ask_tutor_api(request):
    """Main API endpoint"""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=405)
    
    try:
        data = json.loads(request.body)
        question = data.get('question', '').strip()
        subject = data.get('subject', 'General')
        
        if not question:
            return JsonResponse({'error': 'Question is required'}, status=400)
        
        print(f"🤖 Processing: {question[:50]}... ({subject})")
        
        if AI_AVAILABLE and ai_tutor and ai_tutor.model:
            answer = ai_tutor.ask_tutor(question, subject)
        else:
            # Fallback response
            answer = f"""⚠️ AI Tutor Setup in Progress

**Your Question:** {question}
**Subject:** {subject}

**For WAEC Preparation:**
1. Review {subject} textbook
2. Practice past questions (2020-2023)
3. Join study group
4. Ask your teacher

**The AI tutor will be available soon!**"""
        
        return JsonResponse({
            'answer': answer,
            'question': question,
            'subject': subject,
            'ai_available': AI_AVAILABLE,
            'success': True
        })
        
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
def generate_assignment_api(request):
    """Generate assignment"""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    
    try:
        data = json.loads(request.body)
        subject = data.get('subject', 'Mathematics')
        topic = data.get('topic', 'General')
        difficulty = data.get('difficulty', 'medium')
        
        # Mock assignment for now
        assignment = {
            'subject': subject,
            'topic': topic,
            'difficulty': difficulty,
            'questions': [
                {
                    'id': 1,
                    'question': f'Explain the concept of {topic} in {subject}.',
                    'type': 'short_answer',
                    'marks': 10
                },
                {
                    'id': 2,
                    'question': f'Solve a {difficulty} problem related to {topic}.',
                    'type': 'calculation',
                    'marks': 15
                }
            ]
        }
        
        return JsonResponse({
            'assignment': assignment,
            'success': True
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# ========== TEST ENDPOINTS ==========
def test_view(request):
    """Test endpoint"""
    return JsonResponse({
        'status': 'tutor_api is working!',
        'endpoints': {
            'ask_tutor': '/tutor/api/ask/',
            'generate_assignment': '/tutor/api/generate-assignment/',
            'tutor_chat': '/tutor/tutor-chat/',
            'simple_chat': '/tutor/simple-chat/'
        },
        'ai_available': AI_AVAILABLE,
        'model_loaded': AI_AVAILABLE and ai_tutor and ai_tutor.model is not None
    })

def health_check(request):
    """Health check"""
    return JsonResponse({
        'status': 'healthy',
        'service': 'ai_tutor',
        'timestamp': '2024-03-18'
    })