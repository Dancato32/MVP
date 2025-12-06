# ai_tutor/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Assignment routes
    path('generator/', views.assignment_generator, name='assignment_generator'),
    path('generate/', views.assignment_generator, name='assignment_generate'),
    path('assignments/', views.my_ai_assignments, name='my_assignments'),
    path('assignments/', views.my_ai_assignments, name='my_ai_assignments'),  # Add this
    path('assignment/<int:assignment_id>/', views.assignment_detail, name='assignment_detail'),
    path('assignment/<int:assignment_id>/submit/', views.ai_assignment_detail, name='submit_assignment'),
    
    # Tutor chat routes
    path('tutor/', views.tutor_chat, name='tutor_chat'),
    path('tutor/', views.tutor_chat, name='ai_tutor_chat'),  # Add this
    path('tutor/message/', views.chat_message_api, name='chat_message'),
    path('tutor/clear/', views.clear_chat_session, name='clear_chat'),
    
    # Analytics routes
    path('analytics/', views.learning_analytics, name='learning_analytics'),
    path('analytics/', views.learning_analytics, name='ai_learning_analytics'),  # Add this
    
    # API routes
    path('api/explain/', views.explain_concept, name='explain_concept'),
    path('api/explain/', views.explain_concept, name='ai_explain_concept'),  # Add this
    
    # Submission routes
    path('submission/<int:submission_id>/', views.submission_detail, name='submission_detail'),
    path('submission/<int:submission_id>/', views.submission_detail, name='ai_submission_detail'),
]