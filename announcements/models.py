from django.db import models
from django.conf import settings
from accounts.models import Department

class Announcement(models.Model):
    CATEGORY_CHOICES = (
        ('college', 'College'),
        ('department', 'Department'),
        ('academic', 'Academic'),
        ('event', 'Event'),
        ('exam', 'Exam'),
        ('other', 'Other'),
    )
    PRIORITY_CHOICES = (
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    )
    title = models.CharField(max_length=200)
    content = models.TextField()
    category = models.CharField(max_length=15, choices=CATEGORY_CHOICES, default='college')
    department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL, related_name='announcements')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='announcements')
    attachment = models.FileField(upload_to='announcements/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    is_pinned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_pinned', '-created_at']

    def __str__(self):
        return self.title
