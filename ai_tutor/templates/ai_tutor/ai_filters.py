# ai_tutor/templatetags/ai_filters.py
from django import template

register = template.Library()

@register.filter
def incomplete_assignments(assignments):
    """Filter incomplete assignments"""
    return assignments.filter(is_completed=False)

@register.filter
def pending_assignments_count(user):
    """Count pending assignments for a user"""
    return user.ai_assignments.filter(is_completed=False).count()