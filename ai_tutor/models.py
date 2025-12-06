from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import json

class AIAssignment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_assignments')
    title = models.CharField(max_length=200)
    subject = models.CharField(max_length=100)
    topic = models.CharField(max_length=200)
    difficulty = models.CharField(max_length=50, default='medium')
    ai_prompt = models.TextField()
    ai_response = models.JSONField(default=dict)
    questions = models.JSONField(default=list)
    total_points = models.IntegerField(default=100)
    estimated_time = models.IntegerField(default=30)  # in minutes
    is_completed = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_mock = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.student.username}"

class AISubmission(models.Model):
    assignment = models.ForeignKey(AIAssignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_submissions')
    answers = models.JSONField(default=dict)
    ai_grading_response = models.JSONField(default=dict)
    score = models.FloatField(default=0)
    total_possible = models.FloatField(default=100)
    percentage = models.FloatField(default=0)
    overall_feedback = models.TextField(blank=True)
    question_feedback = models.JSONField(default=list)
    strengths = models.JSONField(default=list)
    improvements = models.JSONField(default=list)
    recommendations = models.JSONField(default=list)
    is_graded = models.BooleanField(default=False)
    is_mock = models.BooleanField(default=False)
    submitted_at = models.DateTimeField(auto_now_add=True)
    graded_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-submitted_at']
    
    def __str__(self):
        return f"{self.assignment.title} - {self.student.username} - {self.score}%"

class AITutorSession(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_sessions')
    title = models.CharField(max_length=200)
    messages = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)
    api_calls = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def add_message(self, role, content):
        """Add a message to the session"""
        if not self.messages:
            self.messages = []
        
        self.messages.append({
            'role': role,
            'content': content,
            'timestamp': timezone.now().isoformat()
        })
        
        # Keep only last 50 messages
        if len(self.messages) > 50:
            self.messages = self.messages[-50:]
        
        self.save()
    
    def __str__(self):
        return f"{self.title} - {self.student.username}"

class LearningAnalytics(models.Model):
    student = models.OneToOneField(User, on_delete=models.CASCADE, related_name='ai_analytics')
    total_assignments = models.IntegerField(default=0)
    completed_assignments = models.IntegerField(default=0)
    average_score = models.FloatField(default=0)
    total_learning_time = models.IntegerField(default=0)  # in minutes
    strengths = models.JSONField(default=list)
    weak_areas = models.JSONField(default=list)
    recommendations = models.JSONField(default=list)
    last_updated = models.DateTimeField(auto_now=True)
    
    def update_from_submission(self, submission):
        """Update analytics from a submission"""
        self.total_assignments = AIAssignment.objects.filter(student=self.student).count()
        self.completed_assignments = AIAssignment.objects.filter(
            student=self.student, 
            is_completed=True
        ).count()
        
        # Calculate average score
        graded_submissions = AISubmission.objects.filter(
            student=self.student,
            is_graded=True
        )
        if graded_submissions.exists():
            total_percentage = sum(s.percentage for s in graded_submissions)
            self.average_score = total_percentage / graded_submissions.count()
        
        # Update strengths and weak areas from submission
        if submission.strengths:
            self.strengths = list(set(self.strengths + submission.strengths))
        
        if submission.improvements:
            self.weak_areas = list(set(self.weak_areas + submission.improvements))
        
        self.save()
    
    def __str__(self):
        return f"Analytics - {self.student.username}"