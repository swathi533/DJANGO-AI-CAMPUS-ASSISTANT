from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import TimetableEntry
from .forms import TimetableEntryForm
from accounts.models import Department

@login_required
def timetable_list(request):
    user = request.user
    entries = TimetableEntry.objects.all()
    
    # Initialize variables for template filters
    selected_dept = request.GET.get('department', '')
    selected_sem = request.GET.get('semester', '')
    selected_sec = request.GET.get('section', 'A')
    
    departments = Department.objects.all()
    semesters = range(1, 9)
    
    if user.role == 'student':
        student_profile = getattr(user, 'student_profile', None)
        if student_profile:
            entries = entries.filter(
                department=student_profile.department,
                semester=student_profile.semester,
                section=student_profile.section or 'A'
            )
            selected_dept = student_profile.department.id
            selected_sem = student_profile.semester
            selected_sec = student_profile.section or 'A'
        else:
            entries = TimetableEntry.objects.none()
    elif user.role == 'faculty':
        # Default view for faculty is their teaching schedule
        entries = entries.filter(faculty=user)
    else:
        # Admin can filter
        if selected_dept:
            entries = entries.filter(department_id=selected_dept)
        if selected_sem:
            entries = entries.filter(semester=selected_sem)
        if selected_sec:
            entries = entries.filter(section=selected_sec)
        else:
            # Default empty list if no filters selected for admin to avoid huge loading
            if not selected_dept and not selected_sem:
                entries = TimetableEntry.objects.none()
                
    # Group entries by day
    days_of_week = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
    timetable_data = {day: [] for day in days_of_week}
    
    for entry in entries:
        if entry.day in timetable_data:
            timetable_data[entry.day].append(entry)
            
    # Sort entries of each day by period
    for day in days_of_week:
        timetable_data[day] = sorted(timetable_data[day], key=lambda x: x.period)

    context = {
        'timetable_data': timetable_data,
        'days_of_week': days_of_week,
        'departments': departments,
        'semesters': semesters,
        'selected_dept': int(selected_dept) if selected_dept and selected_dept.isdigit() else selected_dept,
        'selected_sem': int(selected_sem) if selected_sem and selected_sem.isdigit() else selected_sem,
        'selected_sec': selected_sec,
    }
    return render(request, 'timetable/timetable_list.html', context)

@login_required
def timetable_create(request):
    if request.user.role != 'admin':
        messages.error(request, "Permission denied. Admin access only.")
        return redirect('timetable:list')
        
    if request.method == 'POST':
        form = TimetableEntryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Timetable entry created successfully.")
            return redirect('timetable:list')
        else:
            messages.error(request, "Error creating entry. Please correct the fields below.")
    else:
        form = TimetableEntryForm()
    return render(request, 'timetable/timetable_form.html', {'form': form, 'action': 'Create'})

@login_required
def timetable_edit(request, pk):
    if request.user.role != 'admin':
        messages.error(request, "Permission denied. Admin access only.")
        return redirect('timetable:list')
        
    entry = get_object_or_404(TimetableEntry, pk=pk)
    if request.method == 'POST':
        form = TimetableEntryForm(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            messages.success(request, "Timetable entry updated successfully.")
            return redirect('timetable:list')
        else:
            messages.error(request, "Error updating entry.")
    else:
        form = TimetableEntryForm(instance=entry)
    return render(request, 'timetable/timetable_form.html', {'form': form, 'action': 'Edit'})

@login_required
def timetable_delete(request, pk):
    if request.user.role != 'admin':
        messages.error(request, "Permission denied. Admin access only.")
        return redirect('timetable:list')
        
    entry = get_object_or_404(TimetableEntry, pk=pk)
    if request.method == 'POST':
        entry.delete()
        messages.success(request, "Timetable entry deleted successfully.")
    return redirect('timetable:list')
