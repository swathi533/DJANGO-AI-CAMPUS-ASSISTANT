from django import forms
from .models import TimetableEntry
from accounts.models import User

class TimetableEntryForm(forms.ModelForm):
    class Meta:
        model = TimetableEntry
        fields = ['department', 'semester', 'section', 'day', 'period', 'subject', 'faculty', 'room', 'time_start', 'time_end']
        widgets = {
            'time_start': forms.TimeInput(attrs={'type': 'time'}),
            'time_end': forms.TimeInput(attrs={'type': 'time'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter faculty field to only show users with role='faculty'
        self.fields['faculty'].queryset = User.objects.filter(role='faculty')
