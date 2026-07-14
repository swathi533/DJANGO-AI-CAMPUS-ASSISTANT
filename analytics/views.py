from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from django.http import JsonResponse
from accounts.models import Student, Faculty, Department
from django.apps import apps

@login_required
def analytics_dashboard(request):
    # Only faculty and admins should view analytics
    if request.user.role not in ['faculty', 'admin']:
        messages.error(request, "Permission denied. Only staff or admins can view metrics.")
        return redirect('dashboard:home')
        
    # Student distribution by department
    dept_stats = Department.objects.annotate(student_count=Count('students')).values('name', 'student_count')
    dept_labels = [d['name'] for d in dept_stats]
    dept_counts = [d['student_count'] for d in dept_stats]
    
    # Complaints distribution by status
    Complaint = apps.get_model('complaints', 'Complaint')
    complaint_stats = Complaint.objects.values('status').annotate(count=Count('id'))
    
    complaint_map = {item['status']: item['count'] for item in complaint_stats}
    complaint_labels = ['Open', 'In Progress', 'Resolved', 'Closed']
    complaint_counts = [
        complaint_map.get('open', 0),
        complaint_map.get('in_progress', 0),
        complaint_map.get('resolved', 0),
        complaint_map.get('closed', 0)
    ]
    
    # Leave request status distribution
    LeaveRequest = apps.get_model('leave', 'LeaveRequest')
    leave_stats = LeaveRequest.objects.values('status').annotate(count=Count('id'))
    leave_map = {item['status']: item['count'] for item in leave_stats}
    leave_labels = ['Pending', 'Approved', 'Rejected']
    leave_counts = [
        leave_map.get('pending', 0),
        leave_map.get('approved', 0),
        leave_map.get('rejected', 0)
    ]
    
    # Events registration stats
    Event = apps.get_model('events', 'Event')
    events = Event.objects.annotate(reg_count=Count('registrations')).order_by('-date')[:5]
    event_labels = [e.title[:15] + '...' if len(e.title) > 15 else e.title for e in events]
    event_registrations = [e.reg_count for e in events]
    
    context = {
        'total_students': Student.objects.count(),
        'total_faculty': Faculty.objects.count(),
        'total_departments': Department.objects.count(),
        'total_materials': apps.get_model('study_materials', 'StudyMaterial').objects.count(),
        
        # Charts Data
        'dept_labels': dept_labels,
        'dept_counts': dept_counts,
        'complaint_labels': complaint_labels,
        'complaint_counts': complaint_counts,
        'leave_labels': leave_labels,
        'leave_counts': leave_counts,
        'event_labels': event_labels,
        'event_registrations': event_registrations
    }
    return render(request, 'analytics/dashboard.html', context)

@login_required
def analytics_api(request):
    if request.user.role not in ['faculty', 'admin']:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
        
    # Return simple statistics as JSON
    data = {
        'students': Student.objects.count(),
        'faculty': Faculty.objects.count(),
        'departments': Department.objects.count(),
    }
    return JsonResponse(data)
