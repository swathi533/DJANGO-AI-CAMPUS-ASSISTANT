from django.db import models
from django.conf import settings
from accounts.models import Department

class Event(models.Model):
    EVENT_TYPES = (
        ('workshop', 'Workshop'),
        ('seminar', 'Seminar'),
        ('cultural', 'Cultural Fest'),
        ('sports', 'Sports Event'),
        ('tech', 'Technical Event'),
        ('guest_lecture', 'Guest Lecture'),
        ('other', 'Other'),
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES, default='other')
    date = models.DateField()
    time_start = models.TimeField()
    time_end = models.TimeField(null=True, blank=True)
    venue = models.CharField(max_length=200)
    organizer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='organized_events')
    department = models.ForeignKey(Department, null=True, blank=True, on_delete=models.SET_NULL, related_name='events')
    max_participants = models.IntegerField(default=0, help_text="Set to 0 for unlimited registrations.")
    image = models.ImageField(upload_to='events/', blank=True, null=True)
    registration_deadline = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date', 'time_start']

    @property
    def registered_count(self):
        return self.registrations.count()

    def __str__(self):
        return f"{self.title} ({self.date})"

class EventRegistration(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='event_registrations')
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('event', 'user')

    def __str__(self):
        return f"{self.user.username} registered for {self.event.title}"
