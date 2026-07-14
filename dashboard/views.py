from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from accounts.models import Student, Faculty, Department
# Dynamic imports of other apps to avoid circular references and handle missing apps gracefully
from django.apps import apps

@login_required
def home_view(request):
    user = request.user
    
    # Resolve role-based template
    if user.role == 'student':
        return student_dashboard(request)
    elif user.role == 'faculty':
        return faculty_dashboard(request)
    elif user.role == 'admin' or user.is_superuser:
        return admin_dashboard(request)
    else:
        return render(request, 'dashboard/student_dashboard.html')

def student_dashboard(request):
    user = request.user
    student_profile = getattr(user, 'student_profile', None)
    
    # Get announcements
    Announcement = apps.get_model('announcements', 'Announcement')
    announcements = Announcement.objects.filter(is_active=True).order_by('-is_pinned', '-created_at')[:5]
    
    # Get upcoming events
    Event = apps.get_model('events', 'Event')
    upcoming_events = Event.objects.filter(date__gte=timezone.now().date(), is_active=True).order_by('date')[:5]
    
    # Get leave request summary
    LeaveRequest = apps.get_model('leave', 'LeaveRequest')
    my_leaves = LeaveRequest.objects.filter(student=user)
    pending_leaves_count = my_leaves.filter(status='pending').count()
    
    # Study Materials count
    StudyMaterial = apps.get_model('study_materials', 'StudyMaterial')
    total_materials = 0
    if student_profile:
        total_materials = StudyMaterial.objects.filter(
            department=student_profile.department,
            semester=student_profile.semester
        ).count()

    context = {
        'student_profile': student_profile,
        'announcements': announcements,
        'upcoming_events': upcoming_events,
        'pending_leaves_count': pending_leaves_count,
        'total_materials': total_materials,
        'attendance_percentage': 85.4, # sample/default value
        'today': timezone.now(),
    }
    return render(request, 'dashboard/student_dashboard.html', context)

def faculty_dashboard(request):
    user = request.user
    faculty_profile = getattr(user, 'faculty_profile', None)
    
    # Leave requests to approve
    LeaveRequest = apps.get_model('leave', 'LeaveRequest')
    pending_leaves = LeaveRequest.objects.filter(status='pending')
    if faculty_profile:
        # Filter leaves by students in faculty's department
        pending_leaves = pending_leaves.filter(student__student_profile__department=faculty_profile.department)
    pending_leaves_count = pending_leaves.count()
    
    # Get announcements created by the faculty
    Announcement = apps.get_model('announcements', 'Announcement')
    my_announcements = Announcement.objects.filter(created_by=user).order_by('-created_at')[:5]
    
    # Today's classes count
    TimetableEntry = apps.get_model('timetable', 'TimetableEntry')
    today_weekday = timezone.now().strftime('%A')
    today_classes_count = TimetableEntry.objects.filter(faculty=user, day=today_weekday).count()

    # Total students in department
    student_count = 0
    if faculty_profile:
        student_count = Student.objects.filter(department=faculty_profile.department).count()
        
    context = {
        'faculty_profile': faculty_profile,
        'pending_leaves_count': pending_leaves_count,
        'my_announcements': my_announcements,
        'today_classes_count': today_classes_count,
        'student_count': student_count,
        'today': timezone.now(),
    }
    return render(request, 'dashboard/faculty_dashboard.html', context)

def admin_dashboard(request):
    # Total stats
    total_students = Student.objects.count()
    total_faculty = Faculty.objects.count()
    total_depts = Department.objects.count()
    
    # Pending complaints
    Complaint = apps.get_model('complaints', 'Complaint')
    pending_complaints_count = Complaint.objects.filter(status__in=['open', 'in_progress']).count()
    
    # Recent complaints
    recent_complaints = Complaint.objects.all().order_by('-created_at')[:5]
    
    # Active events
    Event = apps.get_model('events', 'Event')
    active_events_count = Event.objects.filter(is_active=True).count()
    
    context = {
        'total_students': total_students,
        'total_faculty': total_faculty,
        'total_depts': total_depts,
        'pending_complaints_count': pending_complaints_count,
        'recent_complaints': recent_complaints,
        'active_events_count': active_events_count,
        'today': timezone.now(),
    }
    return render(request, 'dashboard/admin_dashboard.html', context)
