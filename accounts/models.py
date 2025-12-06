# accounts/models.py
from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserProfile(models.Model):
    USER_TYPE_CHOICES = [
        ('student', '👦 Student'),
        ('teacher', '👨‍🏫 Teacher'),
        ('parent', '👨‍👩‍👧‍👦 Parent'),
        ('admin', '⚙️ Administrator'),
    ]
    
    GRADE_LEVEL_CHOICES = [
        ('primary_1-3', 'Primary 1-3'),
        ('primary_4-6', 'Primary 4-6'),
        ('jhs_1', 'JHS 1 (Form 1)'),
        ('jhs_2', 'JHS 2 (Form 2)'),
        ('jhs_3', 'JHS 3 (Form 3)'),
        ('shs_1', 'SHS 1'),
        ('shs_2', 'SHS 2'),
        ('shs_3', 'SHS 3'),
        ('college', 'College/University'),
        ('other', 'Other'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    # REMOVED default='student' - user_type is now required
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES)
    grade_level = models.CharField(max_length=20, choices=GRADE_LEVEL_CHOICES, blank=True, null=True)
    avatar = models.CharField(max_length=10, default='👦')
    phone = models.CharField(max_length=15, blank=True)
    school = models.CharField(max_length=200, blank=True)
    bio = models.TextField(blank=True)
    date_of_birth = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # For students
    parent_email = models.EmailField(blank=True)
    emergency_contact = models.CharField(max_length=100, blank=True)
    
    # For teachers
    subjects = models.CharField(max_length=200, blank=True)
    qualifications = models.TextField(blank=True)
    teacher_id = models.CharField(max_length=50, blank=True)
    
    class Meta:
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"{self.user.username} - {self.get_user_type_display()}"
    
    def get_avatar_html(self):
        return f'<span style="font-size: 24px;">{self.avatar}</span>'
    
    def is_student(self):
        return self.user_type == 'student'
    
    def is_teacher(self):
        return self.user_type == 'teacher'
    
    def is_parent(self):
        return self.user_type == 'parent'
    
    def is_admin_user(self):
        return self.user_type == 'admin' or self.user.is_superuser

# Updated signal - don't create profile automatically
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        # Profile will be created by the form/views when user_type is selected
        pass

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    # Only save if profile exists
    if hasattr(instance, 'profile'):
        instance.profile.save()