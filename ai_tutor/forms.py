from django import forms

class AssignmentForm(forms.Form):
    TOPIC_CHOICES = [
        ('mathematics', 'Mathematics'),
        ('science', 'Science'),
        ('english', 'English'),
        ('history', 'History'),
        ('geography', 'Geography'),
        ('coding', 'Coding'),
        ('general', 'General Knowledge'),
    ]
    
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    
    topic = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., Fractions, Photosynthesis, Verbs'
        }),
        label='What topic would you like to practice?'
    )
    
    subject = forms.ChoiceField(
        choices=TOPIC_CHOICES,
        required=True,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Subject'
    )
    
    difficulty = forms.ChoiceField(
        choices=DIFFICULTY_CHOICES,
        required=True,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label='Difficulty Level'
    )
    
    num_questions = forms.IntegerField(
        min_value=1,
        max_value=20,
        initial=5,
        widget=forms.NumberInput(attrs={'class': 'form-control'}),
        label='Number of Questions'
    )

class SubmissionForm(forms.Form):
    def __init__(self, *args, **kwargs):
        questions = kwargs.pop('questions', [])
        super().__init__(*args, **kwargs)
        
        for question in questions:
            field_name = f'answer_{question["id"]}'
            
            if question['type'] == 'multiple_choice':
                self.fields[field_name] = forms.ChoiceField(
                    choices=[(opt, opt) for opt in question['options']],
                    widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
                    label=question['question_text']
                )
            elif question['type'] == 'true_false':
                self.fields[field_name] = forms.ChoiceField(
                    choices=[('True', 'True'), ('False', 'False')],
                    widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
                    label=question['question_text']
                )
            else:
                self.fields[field_name] = forms.CharField(
                    widget=forms.Textarea(attrs={
                        'class': 'form-control',
                        'rows': 3,
                        'placeholder': 'Type your answer here...'
                    }),
                    label=question['question_text'],
                    required=False
                )