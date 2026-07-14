from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.apps import apps
from django.db.models import Q
from accounts.models import User, Student, Faculty

@login_required
def global_search(request):
    query = request.GET.get('q', '').strip()
    
    results = {
        'students': [],
        'faculty': [],
        'announcements': [],
        'events': [],
        'materials': [],
        'complaints': [],
        'total_count': 0
    }
    
    if query:
        # Search Students
        results['students'] = Student.objects.filter(
            Q(enrollment_number__icontains=query) |
            Q(user__username__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(department__name__icontains=query)
        ).select_related('user', 'department')[:5]
        
        # Search Faculty
        results['faculty'] = Faculty.objects.filter(
            Q(employee_id__icontains=query) |
            Q(user__username__icontains=query) |
            Q(user__first_name__icontains=query) |
            Q(user__last_name__icontains=query) |
            Q(department__name__icontains=query) |
            Q(designation__icontains=query)
        ).select_related('user', 'department')[:5]
        
        # Search Announcements
        Announcement = apps.get_model('announcements', 'Announcement')
        results['announcements'] = Announcement.objects.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(category__icontains=query)
        )[:5]
        
        # Search Events
        Event = apps.get_model('events', 'Event')
        results['events'] = Event.objects.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(venue__icontains=query) |
            Q(event_type__icontains=query)
        )[:5]
        
        # Search Study Materials
        StudyMaterial = apps.get_model('study_materials', 'StudyMaterial')
        results['materials'] = StudyMaterial.objects.filter(
            Q(title__icontains=query) |
            Q(subject__icontains=query) |
            Q(description__icontains=query) |
            Q(material_type__icontains=query)
        )[:5]
        
        # Search Complaints (Admins can search all, students search their own)
        Complaint = apps.get_model('complaints', 'Complaint')
        complaints_qs = Complaint.objects.all()
        if request.user.role == 'student':
            complaints_qs = complaints_qs.filter(submitted_by=request.user)
            
        results['complaints'] = complaints_qs.filter(
            Q(subject__icontains=query) |
            Q(description__icontains=query) |
            Q(category__icontains=query)
        )[:5]
        
        # Calculate total counts
        results['total_count'] = (
            len(results['students']) +
            len(results['faculty']) +
            len(results['announcements']) +
            len(results['events']) +
            len(results['materials']) +
            len(results['complaints'])
        )
        
    return render(request, 'search/search_results.html', {
        'query': query,
        'results': results,
    })
