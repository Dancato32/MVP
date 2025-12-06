# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm, LoginForm
from .models import UserProfile

def login_view(request):
    if request.user.is_authenticated:
        # Redirect to appropriate dashboard
        return redirect_to_dashboard(request.user)
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username_or_email = form.cleaned_data['username_or_email']
            password = form.cleaned_data['password']
            remember_me = form.cleaned_data['remember_me']
            
            # Try to authenticate by username first
            user = authenticate(request, username=username_or_email, password=password)
            
            # If authentication by username fails, try by email
            if user is None:
                try:
                    user_obj = User.objects.get(email=username_or_email)
                    user = authenticate(request, username=user_obj.username, password=password)
                except User.DoesNotExist:
                    pass
            
            if user is not None:
                auth_login(request, user)
                
                # Set session expiry based on remember_me
                if not remember_me:
                    request.session.set_expiry(0)  # Browser session
                else:
                    request.session.set_expiry(30 * 24 * 60 * 60)  # 30 days
                
                messages.success(request, f'Welcome back, {user.username}! 🎉')
                
                # Redirect based on user type
                return redirect_to_dashboard(user)
            else:
                messages.error(request, 'Invalid username/email or password.')
    else:
        form = LoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})

def redirect_to_dashboard(user):
    """Helper function to redirect user to appropriate dashboard"""
    if hasattr(user, 'profile'):
        profile = user.profile
        if profile.user_type == 'student':
            return redirect('student_dashboard')
        elif profile.user_type == 'teacher':
            return redirect('teacher_dashboard')
        elif profile.user_type == 'parent':
            return redirect('parent_dashboard')
        elif profile.user_type == 'admin' or user.is_superuser:
            return redirect('admin_dashboard')
    
    # Default fallback
    return redirect('home')

def signup(request):
    if request.user.is_authenticated:
        return redirect_to_dashboard(request.user)
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, f'Account created for {user.username}! Welcome! 🎉')
            
            # Redirect based on user type
            return redirect_to_dashboard(user)
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'accounts/signup.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')

@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html')

@login_required
def complete_profile(request):
    """View for users who don't have a profile yet"""
    if hasattr(request.user, 'profile'):
        return redirect('profile')
    
    if request.method == 'POST':
        user_type = request.POST.get('user_type')
        if user_type in dict(UserProfile.USER_TYPE_CHOICES).keys():
            UserProfile.objects.create(
                user=request.user,
                user_type=user_type
            )
            messages.success(request, 'Profile completed successfully!')
            return redirect_to_dashboard(request.user)
        else:
            messages.error(request, 'Please select a valid user type.')
    
    return render(request, 'accounts/complete_profile.html')