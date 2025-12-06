# dashboards/views.py
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from accounts.models import UserProfile

@login_required
def dashboard_redirect(request):
    """Redirect users to their appropriate dashboard"""
    try:
        profile = request.user.profile
        
        if request.user.is_superuser:
            return redirect('admin_dashboard')
        elif profile.user_type == 'teacher':
            return redirect('teacher_dashboard')
        elif profile.user_type == 'parent':
            return redirect('parent_dashboard')
        elif profile.user_type == 'admin':
            return redirect('admin_dashboard')
        else:  # Default to student
            return redirect('student_dashboard')
            
    except UserProfile.DoesNotExist:
        # If no profile exists, create one and redirect to student dashboard
        UserProfile.objects.create(user=request.user, user_type='student')
        return redirect('student_dashboard')

@login_required
def student_dashboard(request):
    """Student dashboard view"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user, user_type='student')
    
    # Only allow students to access this dashboard
    if not profile.is_student() and not request.user.is_superuser:
        return redirect('dashboard_redirect')
    
    context = {
        'title': 'Student Dashboard',
        'user_type': 'student',
        'profile': profile,
        'daily_streak': 5,
        'total_points': 1250,
        'completed_lessons': 24,
    }
    return render(request, 'dashboards/student_dashboard.html', context)

@login_required
def teacher_dashboard(request):
    """Teacher dashboard view"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user, user_type='teacher')
    
    # Only allow teachers to access this dashboard
    if not profile.is_teacher() and not request.user.is_superuser:
        return redirect('dashboard_redirect')
    
    context = {
        'title': 'Teacher Dashboard',
        'user_type': 'teacher',
        'profile': profile,
    }
    return render(request, 'dashboards/teacher_dashboard.html', context)

@login_required
def admin_dashboard(request):
    """Admin dashboard view"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user, user_type='admin')
    
    # Only allow admins to access this dashboard
    if not profile.is_admin_user() and not request.user.is_superuser:
        return redirect('dashboard_redirect')
    
    context = {
        'title': 'Admin Dashboard',
        'user_type': 'admin',
        'profile': profile,
    }
    return render(request, 'dashboards/admin_dashboard.html', context)

@login_required
def parent_dashboard(request):
    """Parent dashboard view"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user, user_type='parent')
    
    # Only allow parents to access this dashboard
    if not profile.is_parent() and not request.user.is_superuser:
        return redirect('dashboard_redirect')
    
    context = {
        'title': 'Parent Dashboard',
        'user_type': 'parent',
        'profile': profile,
    }
    return render(request, 'dashboards/parent_dashboard.html', context)