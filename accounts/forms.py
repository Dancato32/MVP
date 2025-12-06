# accounts/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import UserProfile

class CustomUserCreationForm(UserCreationForm):
    USER_TYPE_CHOICES = [
        ('student', '👦 I am a Student'),
        ('teacher', '👨‍🏫 I am a Teacher'),
        ('parent', '👨‍👩‍👧‍👦 I am a Parent'),
    ]
    
    user_type = forms.ChoiceField(
        choices=USER_TYPE_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label='I am a:',
        required=True,  # Make this required
        # REMOVED initial='student'
    )
    
    email = forms.EmailField(required=True, label='Email Address')
    first_name = forms.CharField(required=True, max_length=30, label='First Name')
    last_name = forms.CharField(required=True, max_length=30, label='Last Name')
    
    # Student specific fields
    grade_level = forms.ChoiceField(
        choices=UserProfile.GRADE_LEVEL_CHOICES,
        required=False,
        label='Grade Level (for students)'
    )
    parent_email = forms.EmailField(
        required=False,
        label="Parent's Email (for students)",
        help_text="Optional - for progress updates"
    )
    
    # Teacher specific fields
    subjects = forms.CharField(
        required=False,
        max_length=200,
        label='Subjects you teach (for teachers)',
        widget=forms.TextInput(attrs={'placeholder': 'e.g., Mathematics, English'})
    )
    teacher_id = forms.CharField(
        required=False,
        max_length=50,
        label='Teacher ID (if applicable)'
    )
    
    # Parent specific fields
    phone = forms.CharField(
        required=False,
        max_length=15,
        label='Phone Number (for parents)'
    )
    
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'user_type', 
                  'grade_level', 'parent_email', 'subjects', 'teacher_id', 'phone',
                  'password1', 'password2']
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered. Please use a different email.")
        return email
    
    def clean_user_type(self):
        user_type = self.cleaned_data.get('user_type')
        if not user_type:
            raise forms.ValidationError("Please select your account type.")
        return user_type
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            
            # Get user_type
            user_type = self.cleaned_data.get('user_type')
            if not user_type:
                raise ValueError("User type is required")
            
            # Create user profile with selected user type
            profile = UserProfile.objects.create(
                user=user,
                user_type=user_type
            )
            
            # Set fields based on user type
            if user_type == 'student':
                profile.grade_level = self.cleaned_data['grade_level']
                profile.parent_email = self.cleaned_data['parent_email']
                profile.avatar = '👦'
            elif user_type == 'teacher':
                profile.subjects = self.cleaned_data['subjects']
                profile.teacher_id = self.cleaned_data['teacher_id']
                profile.avatar = '👨‍🏫'
                # Make teacher a staff member
                user.is_staff = True
                user.save()
            elif user_type == 'parent':
                profile.phone = self.cleaned_data['phone']
                profile.avatar = '👨‍👩‍👧‍👦'
            
            profile.save()
        
        return user

class LoginForm(forms.Form):
    username_or_email = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter username or email',
            'autocomplete': 'username'
        }),
        label='Username or Email'
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
            'autocomplete': 'current-password'
        }),
        label='Password'
    )
    remember_me = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Remember me for 30 days'
    )