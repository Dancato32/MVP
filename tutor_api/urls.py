# tutor_api/urls.py - COMPLETE VERSION
from django.urls import path
from . import views

app_name = 'tutor_api'

urlpatterns = [
    # Page views
    path('tutor-chat/', views.tutor_chat, name='tutor_chat'),
    path('assignment-generator/', views.assignment_generator, name='assignment_generator'),
    path('my-assignments/', views.my_assignments, name='my_assignments'),
    path('learning-analytics/', views.learning_analytics, name='learning_analytics'),
    path('explain-concept/', views.explain_concept, name='explain_concept'),
    # path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    path('simple-chat/', views.simple_chat, name='simple_chat'),
    # path('learning-games/', views.dashboard_redirect, name='dashboard_redirect'),

    
    # API endpoints
    path('api/ask/', views.ask_tutor_api, name='ask_tutor_api'),
    path('api/generate-assignment/', views.generate_assignment_api, name='generate_assignment_api'),
    
    # Test endpoints
    path('test/', views.test_view, name='test'),
    path('health/', views.health_check, name='health_check'),
]