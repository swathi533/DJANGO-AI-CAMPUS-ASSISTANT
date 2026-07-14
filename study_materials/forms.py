from django import forms
from .models import StudyMaterial

class StudyMaterialForm(forms.ModelForm):
    class Meta:
        model = StudyMaterial
        fields = ['title', 'description', 'file', 'department', 'semester', 'subject', 'material_type']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
