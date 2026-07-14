from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Department, Student, Faculty

class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'is_staff']
    list_filter = ['role', 'is_staff', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Profile Information', {'fields': ('role', 'phone', 'profile_picture', 'date_of_birth', 'bio')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Profile Information', {'fields': ('role', 'phone', 'profile_picture', 'date_of_birth', 'bio')}),
    )

class StudentAdmin(admin.ModelAdmin):
    list_display = ['enrollment_number', 'user', 'department', 'semester', 'section']
    search_fields = ['enrollment_number', 'user__username', 'user__first_name', 'user__last_name']
    list_filter = ['department', 'semester', 'section']

class FacultyAdmin(admin.ModelAdmin):
    list_display = ['employee_id', 'user', 'department', 'designation']
    search_fields = ['employee_id', 'user__username', 'user__first_name', 'user__last_name']
    list_filter = ['department', 'designation']

class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'head']
    search_fields = ['name', 'code']

admin.site.register(User, CustomUserAdmin)
admin.site.register(Department, DepartmentAdmin)
admin.site.register(Student, StudentAdmin)
admin.site.register(Faculty, FacultyAdmin)
