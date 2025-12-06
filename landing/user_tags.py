# landing/templatetags/user_tags.py
from django import template

register = template.Library()

@register.filter
def pending_assignments_count(user):
    """Return count of pending assignments for a user"""
    if hasattr(user, 'ai_assignments'):
        try:
            return user.ai_assignments.filter(is_completed=False).count()
        except:
            return 0
    return 0

@register.filter
def pending_assignments(user):
    """Return pending assignments for a user"""
    if hasattr(user, 'ai_assignments'):
        try:
            return user.ai_assignments.filter(is_completed=False)[:5]
        except:
            return []
    return []