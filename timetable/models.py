from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from accounts.models import Department

class TimetableEntry(models.Model):
    DAY_CHOICES = (
        ('Monday', 'Monday'),
        ('Tuesday', 'Tuesday'),
        ('Wednesday', 'Wednesday'),
        ('Thursday', 'Thursday'),
        ('Friday', 'Friday'),
        ('Saturday', 'Saturday'),
    )
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='timetable_entries')
    semester = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    section = models.CharField(max_length=5, default='A')
    day = models.CharField(max_length=15, choices=DAY_CHOICES)
    period = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    subject = models.CharField(max_length=100)
    faculty = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={'role': 'faculty'}, related_name='teaching_schedules')
    room = models.CharField(max_length=20)
    time_start = models.TimeField()
    time_end = models.TimeField()

    class Meta:
        ordering = ['day', 'period']
        unique_together = ('department', 'semester', 'section', 'day', 'period')

    def __str__(self):
        return f"{self.department.code} S{self.semester}-{self.section} | {self.day} P{self.period} - {self.subject}"
