# dashboards/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Dashboard redirect (general dashboard URL)
    path('', views.dashboard_redirect, name='dashboard_redirect'),
   
    # Specific dashboard URLs
    path('student/', views.student_dashboard, name='student_dashboard'),
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('admin/', views.admin_dashboard, name='admin_dashboard'),
    path('parent/', views.parent_dashboard, name='parent_dashboard'),
]