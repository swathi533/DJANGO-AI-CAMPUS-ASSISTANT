from django import forms
from .models import Complaint
from accounts.models import User

class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['subject', 'description', 'category', 'priority', 'attachment']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

class ComplaintResolutionForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['status', 'assigned_to', 'resolution']
        widgets = {
            'resolution': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Provide details of the resolution...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter assigned_to field to only show faculty or admins
        self.fields['assigned_to'].queryset = User.objects.filter(role__in=['faculty', 'admin'])
        self.fields['assigned_to'].required = False
