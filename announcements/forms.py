from django import forms
from .models import Announcement

class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ['title', 'content', 'category', 'department', 'priority', 'attachment', 'is_pinned', 'is_active']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 5}),
        }
