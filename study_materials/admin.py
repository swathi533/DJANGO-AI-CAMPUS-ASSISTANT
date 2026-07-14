from django.contrib import admin
from .models import StudyMaterial

class StudyMaterialAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'department', 'semester', 'material_type', 'downloads', 'uploaded_by']
    list_filter = ['material_type', 'department', 'semester']
    search_fields = ['title', 'subject', 'description']

admin.site.register(StudyMaterial, StudyMaterialAdmin)
