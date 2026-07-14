from django.contrib import admin
from .models import LeaveRequest

class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ['student', 'leave_type', 'start_date', 'end_date', 'status', 'approved_by']
    list_filter = ['status', 'leave_type', 'start_date']
    search_fields = ['student__username', 'reason', 'remarks']

admin.site.register(LeaveRequest, LeaveRequestAdmin)
