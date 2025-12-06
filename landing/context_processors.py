# landing/context_processors.py (or accounts/context_processors.py)
def user_context(request):
    context = {}
    if request.user.is_authenticated:
        # Get pending assignments count
        try:
            pending_count = request.user.ai_assignments.filter(is_completed=False).count()
            context['pending_assignments_count'] = pending_count
            context['has_pending_assignments'] = pending_count > 0
        except (AttributeError, Exception):
            # In case the model doesn't exist yet or other errors
            context['pending_assignments_count'] = 0
            context['has_pending_assignments'] = False
        
        # Get pending assignments queryset for dropdown
        try:
            context['pending_assignments'] = request.user.ai_assignments.filter(is_completed=False)[:5]
        except (AttributeError, Exception):
            context['pending_assignments'] = []
    
    return context