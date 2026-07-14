import os
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from accounts.models import Department

class StudyMaterial(models.Model):
    MATERIAL_TYPES = (
        ('notes', 'Lecture Notes'),
        ('assignment', 'Assignment Brief'),
        ('previous_paper', 'Previous Year Paper'),
        ('syllabus', 'Syllabus copy'),
        ('reference', 'Reference Book/Material'),
        ('other', 'Other'),
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='study_materials/')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='study_materials')
    semester = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(8)])
    subject = models.CharField(max_length=100)
    material_type = models.CharField(max_length=20, choices=MATERIAL_TYPES, default='notes')
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='uploaded_materials')
    downloads = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def file_extension(self):
        name, ext = os.path.splitext(self.file.name)
        return ext.replace('.', '').upper()

    @property
    def file_size_display(self):
        try:
            size = self.file.size
            if size < 1024:
                return f"{size} B"
            elif size < 1048576:
                return f"{round(size / 1024, 1)} KB"
            else:
                return f"{round(size / 1048576, 1)} MB"
        except Exception:
            return "Unknown Size"

    def __str__(self):
        return f"{self.title} - {self.subject} (Sem {self.semester})"
