from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Avg, Count, Sum
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
import json
from datetime import timedelta

from .models import AIAssignment, AISubmission, AITutorSession, LearningAnalytics
from .services import GeminiAIService
from .forms import AssignmentForm, SubmissionForm

@login_required
def ai_assignment_generator(request):
    """View to generate AI assignments"""
    if request.method == 'POST':
        form = AssignmentForm(request.POST)
        if form.is_valid():
            try:
                # Get form data
                topic = form.cleaned_data['topic']
                subject = form.cleaned_data['subject']
                difficulty = form.cleaned_data['difficulty']
                num_questions = form.cleaned_data['num_questions']
                
                # Generate assignment using AI
                ai_service = GeminiAIService()
                assignment_data = ai_service.generate_assignment(
                    topic=topic,
                    subject=subject,
                    difficulty=difficulty,
                    num_questions=num_questions,
                    student_level=getattr(request.user.profile, 'grade_level', 'primary') if hasattr(request.user, 'profile') else 'primary'
                )
                
                # Check if this is mock data
                if assignment_data.get('is_mock', False):
                    messages.info(request, '⚠️ Using demo mode. Get a Gemini API key for real AI assignments!')
                
                # Save to database
                assignment = AIAssignment.objects.create(
                    student=request.user,
                    title=assignment_data.get('assignment_title', f"{topic} Assignment"),
                    subject=subject,
                    topic=topic,
                    difficulty=difficulty,
                    ai_prompt=f"Generate {num_questions} questions about {topic}",
                    ai_response=assignment_data,
                    questions=assignment_data.get('questions', []),
                    total_points=assignment_data.get('total_points', 100),
                    estimated_time=assignment_data.get('estimated_time_minutes', 30),
                    is_mock=assignment_data.get('is_mock', False)
                )
                
                messages.success(request, 'Success! Assignment generated successfully!')
                return redirect('ai_assignment_detail', assignment_id=assignment.id)
                
            except Exception as e:
                messages.error(request, f'Error generating assignment: {str(e)}')
                return render(request, 'ai_tutor/assignment_generator.html', {
                    'form': form,
                    'title': 'AI Assignment Generator'
                })
    
    else:
        form = AssignmentForm()
    
    return render(request, 'ai_tutor/assignment_generator.html', {
        'form': form,
        'title': 'AI Assignment Generator'
    })

@login_required
def ai_assignment_detail(request, assignment_id):
    """View a specific AI-generated assignment"""
    assignment = get_object_or_404(AIAssignment, id=assignment_id, student=request.user)
    
    # Get data from ai_response JSON field
    assignment_data = assignment.ai_response if assignment.ai_response else {}
    questions = assignment.questions if assignment.questions else []
    
    if request.method == 'POST':
        # Handle submission
        answers = {}
        for key, value in request.POST.items():
            if key.startswith('question_'):
                question_id = key.replace('question_', '')
                answers[question_id] = value
        
        # Create submission
        submission = AISubmission.objects.create(
            assignment=assignment,
            student=request.user,
            answers=answers
        )
        
        try:
            # Grade using AI
            ai_service = GeminiAIService()
            grading_result = ai_service.grade_submission(
                assignment_data={
                    'questions': assignment.questions,
                    'total_points': assignment.total_points,
                    'topic': assignment.topic,
                    'subject': assignment.subject
                },
                student_answers=answers
            )
            
            # Update submission with grading results
            submission.ai_grading_response = grading_result
            submission.score = grading_result.get('overall_score', 0)
            submission.total_possible = grading_result.get('total_possible', 100)
            submission.percentage = grading_result.get('percentage', 0)
            submission.overall_feedback = grading_result.get('overall_feedback', '')
            submission.question_feedback = grading_result.get('question_feedback', [])
            submission.strengths = grading_result.get('strengths', [])
            submission.improvements = grading_result.get('areas_for_improvement', [])
            submission.recommendations = grading_result.get('recommendations', [])
            submission.is_graded = True
            submission.graded_at = timezone.now()
            submission.is_mock = grading_result.get('is_mock', False)
            submission.save()
            
            # Update assignment status
            if len(answers) >= len(assignment.questions):
                assignment.is_completed = True
                assignment.completed_at = timezone.now()
                assignment.save()
            
            # Update analytics
            analytics, created = LearningAnalytics.objects.get_or_create(student=request.user)
            analytics.update_from_submission(submission)
            
            if submission.is_mock:
                messages.info(request, '⚠️ Assignment graded in demo mode. Get API key for real AI grading!')
            else:
                messages.success(request, 'Assignment submitted and graded!')
            
            return redirect('ai_submission_detail', submission_id=submission.id)
            
        except Exception as e:
            messages.error(request, f'Error grading assignment: {str(e)}')
            return redirect('ai_assignment_detail', assignment_id=assignment.id)
    
    # RENDER THE CORRECT TEMPLATE - changed from assignment_detail.html to generate_assignment.html
    return render(request, 'ai_tutor/generate_assignment.html', {
        'assignment': assignment,
        'assignment_data': assignment_data,
        'questions': questions,
        'title': assignment.title
    })

@login_required
def ai_tutor_chat(request):
    """Main chat interface"""
    # Get or create active session
    session = AITutorSession.objects.filter(
        student=request.user,
        is_active=True
    ).first()
    
    if not session:
        session = AITutorSession.objects.create(
            student=request.user,
            title=f"Tutor Session {timezone.now().strftime('%Y-%m-%d')}",
            messages=[]
        )
    
    # Convert messages for template
    chat_messages = []
    for msg in session.messages:
        chat_messages.append({
            'text': msg['content'],
            'sender': 'user' if msg['role'] == 'user' else 'ai',
            'timestamp': timezone.now()
        })
    
    return render(request, 'ai_tutor/tutor_chat.html', {
        'session': session,
        'chat_messages': chat_messages,
        'title': 'AI Tutor Chat'
    })

@login_required
@csrf_exempt
def chat_message_api(request):
    """API endpoint for chat messages (AJAX)"""
    if request.method == 'POST':
        try:
            # Get the message
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                data = json.loads(request.body)
                user_message = data.get('message', '').strip()
            else:
                user_message = request.POST.get('message', '').strip()
            
            if not user_message:
                return JsonResponse({'success': False, 'error': 'No message provided'})
            
            # Get or create active session
            session, created = AITutorSession.objects.get_or_create(
                student=request.user,
                is_active=True,
                defaults={
                    'title': f"Session {timezone.now().strftime('%Y-%m-%d %H:%M')}",
                    'messages': []
                }
            )
            
            # Add user message
            session.add_message('user', user_message)
            
            # Get AI response
            ai_service = GeminiAIService()
            context = {
                'student_name': request.user.get_full_name() or request.user.username,
                'grade_level': getattr(request.user.profile, 'grade_level', 'primary') if hasattr(request.user, 'profile') else 'primary',
                'subject': 'General Learning'
            }
            
            ai_response = ai_service.chat_with_tutor(
                messages=session.messages,
                context=context
            )
            
            # Add AI response
            session.add_message('assistant', ai_response)
            session.save()
            
            # Check if this is mock mode
            is_mock = ai_service.mock_mode
            
            return JsonResponse({
                'success': True,
                'ai_response': ai_response,
                'session_id': session.id,
                'is_mock': is_mock
            })
            
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'error': 'Invalid JSON'})
        except Exception as e:
            print(f"Error in chat_message_api: {e}")
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Method not allowed'})

@login_required
def ai_learning_analytics(request):
    """View learning analytics powered by AI"""
    analytics, created = LearningAnalytics.objects.get_or_create(student=request.user)
    
    # Get recent submissions
    recent_submissions = AISubmission.objects.filter(
        student=request.user
    ).select_related('assignment').order_by('-submitted_at')[:10]
    
    # Get assignment progress
    assignments = AIAssignment.objects.filter(
        student=request.user
    ).order_by('-created_at')
    
    # Calculate stats
    total_assignments = assignments.count()
    completed_assignments = assignments.filter(is_completed=True).count()
    
    # Get average score from graded submissions
    graded_submissions = AISubmission.objects.filter(
        student=request.user,
        is_graded=True
    )
    average_score = graded_submissions.aggregate(avg_score=Avg('percentage'))['avg_score'] or 0
    
    # Calculate progress percentage
    progress_percentage = (completed_assignments / total_assignments * 100) if total_assignments > 0 else 0
    
    # Get recent activity
    recent_activity = []
    today = timezone.now().date()
    
    for i in range(7):
        date = today - timedelta(days=i)
        submissions_count = AISubmission.objects.filter(
            student=request.user,
            submitted_at__date=date
        ).count()
        recent_activity.append({
            'date': date.strftime('%a'),
            'count': submissions_count
        })
    
    recent_activity.reverse()
    
    return render(request, 'ai_tutor/learning_analytics.html', {
        'analytics': analytics,
        'recent_submissions': recent_submissions,
        'assignments': assignments,
        'total_assignments': total_assignments,
        'completed_assignments': completed_assignments,
        'average_score': round(average_score, 1),
        'progress_percentage': round(progress_percentage, 1),
        'recent_activity': recent_activity,
        'title': 'Learning Analytics'
    })

@login_required
@csrf_exempt
def explain_concept(request):
    """Get AI explanation for a concept"""
    if request.method == 'POST':
        try:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                data = json.loads(request.body)
                concept = data.get('concept', '').strip()
            else:
                concept = request.POST.get('concept', '').strip()
            
            if not concept:
                return JsonResponse({'success': False, 'error': 'No concept provided'})
            
            ai_service = GeminiAIService()
            explanation = ai_service.explain_concept(
                concept=concept,
                student_level=getattr(request.user.profile, 'grade_level', 'primary') if hasattr(request.user, 'profile') else 'primary'
            )
            
            is_mock = explanation.get('is_mock', False) or ai_service.mock_mode
            
            return JsonResponse({
                'success': True,
                'explanation': explanation,
                'is_mock': is_mock
            })
            
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})

@login_required
def my_ai_assignments(request):
    """List all AI assignments for the user"""
    assignments = AIAssignment.objects.filter(
        student=request.user
    ).order_by('-created_at')
    
    return render(request, 'ai_tutor/my_assignments.html', {
        'assignments': assignments,
        'title': 'My AI Assignments'
    })

@login_required
def ai_submission_detail(request, submission_id):
    """View detailed results of a submission"""
    submission = get_object_or_404(AISubmission, id=submission_id, student=request.user)
    
    return render(request, 'ai_tutor/submission_detail.html', {
        'submission': submission,
        'assignment': submission.assignment,
        'title': 'Submission Results'
    })

@login_required
def clear_chat_session(request):
    """Clear current chat session"""
    session = AITutorSession.objects.filter(
        student=request.user,
        is_active=True
    ).first()
    
    if session:
        session.messages = []
        session.save()
        messages.success(request, 'Chat cleared!')
    
    return redirect('ai_tutor_chat')

# Added missing views for URLs
@login_required
def assignment_generator(request):
    """Alias for ai_assignment_generator"""
    return ai_assignment_generator(request)

@login_required 
def assignment_detail(request, assignment_id):
    """Alias for ai_assignment_detail"""
    return ai_assignment_detail(request, assignment_id)

@login_required
def submission_detail(request, submission_id):
    """Alias for ai_submission_detail"""
    return ai_submission_detail(request, submission_id)

@login_required
def tutor_chat(request):
    """Alias for ai_tutor_chat"""
    return ai_tutor_chat(request)

@login_required
def learning_analytics(request):
    """Alias for ai_learning_analytics"""
    return ai_learning_analytics(request)