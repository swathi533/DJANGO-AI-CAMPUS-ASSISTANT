from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import LeaveRequest
from .forms import LeaveRequestForm, LeaveApprovalForm
from notifications.models import create_notification
from accounts.models import User, Faculty, Student

@login_required
def leave_list(request):
    user = request.user
    leave_requests = LeaveRequest.objects.all()
    
    # Filter list based on role
    if user.role == 'student':
        leave_requests = leave_requests.filter(student=user)
    elif user.role == 'faculty':
        faculty_profile = getattr(user, 'faculty_profile', None)
        if faculty_profile:
            # Filter leaves of students in the faculty's department
            leave_requests = leave_requests.filter(student__student_profile__department=faculty_profile.department)
        else:
            leave_requests = LeaveRequest.objects.none()
            
    # Apply status filter if present
    status_filter = request.GET.get('status', 'all')
    if status_filter in ['pending', 'approved', 'rejected']:
        leave_requests = leave_requests.filter(status=status_filter)
        
    paginator = Paginator(leave_requests, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'leave/leave_list.html', {
        'page_obj': page_obj,
        'status_filter': status_filter
    })

@login_required
def leave_create(request):
    if request.user.role != 'student':
        messages.error(request, "Only students can apply for leaves.")
        return redirect('leave:list')
        
    if request.method == 'POST':
        form = LeaveRequestForm(request.POST, request.FILES)
        if form.is_valid():
            leave = form.save(commit=False)
            leave.student = request.user
            leave.status = 'pending'
            leave.save()
            
            # Notify faculty in the student's department
            student_profile = getattr(request.user, 'student_profile', None)
            if student_profile:
                department_faculty = Faculty.objects.filter(department=student_profile.department)
                for fac in department_faculty:
                    create_notification(
                        user=fac.user,
                        title="New Leave Request Submitted",
                        message=f"{request.user.get_full_name() or request.user.username} has applied for {leave.get_leave_type_display()} from {leave.start_date} to {leave.end_date}.",
                        notification_type='leave',
                        link=f"/leave/{leave.id}/",
                        icon='bi-calendar-plus'
                    )
            
            messages.success(request, "Leave request submitted successfully.")
            return redirect('leave:list')
        else:
            messages.error(request, "Failed to submit leave request. Please check the fields.")
    else:
        form = LeaveRequestForm()
    return render(request, 'leave/leave_form.html', {'form': form})

@login_required
def leave_detail(request, pk):
    leave = get_object_or_404(LeaveRequest, pk=pk)
    
    # Check permissions (student uploader, department faculty, or admin)
    user = request.user
    if user.role == 'student' and leave.student != user:
        messages.error(request, "Permission denied.")
        return redirect('leave:list')
    elif user.role == 'faculty':
        faculty_profile = getattr(user, 'faculty_profile', None)
        if faculty_profile and leave.student.student_profile.department != faculty_profile.department:
            messages.error(request, "Permission denied.")
            return redirect('leave:list')
            
    approval_form = None
    if leave.status == 'pending' and user.role in ['faculty', 'admin']:
        approval_form = LeaveApprovalForm(instance=leave)
        
    return render(request, 'leave/leave_detail.html', {
        'leave': leave,
        'approval_form': approval_form
    })

@login_required
def leave_approve(request, pk):
    leave = get_object_or_404(LeaveRequest, pk=pk)
    user = request.user
    
    # Check permissions
    if user.role not in ['faculty', 'admin']:
        messages.error(request, "Permission denied.")
        return redirect('leave:list')
        
    if request.method == 'POST' and leave.status == 'pending':
        form = LeaveApprovalForm(request.POST, instance=leave)
        if form.is_valid():
            updated_leave = form.save(commit=False)
            updated_leave.approved_by = user
            updated_leave.save()
            
            # Notify student
            status_text = "approved" if updated_leave.status == "approved" else "rejected"
            create_notification(
                user=updated_leave.student,
                title=f"Leave Request {status_text.capitalize()}",
                message=f"Your leave request from {updated_leave.start_date} to {updated_leave.end_date} has been {status_text} by Prof. {user.last_name}.",
                notification_type='leave',
                link=f"/leave/{updated_leave.id}/",
                icon='bi-check-circle' if updated_leave.status == 'approved' else 'bi-x-circle'
            )
            
            messages.success(request, f"Leave request status updated to: {updated_leave.status.upper()}")
            return redirect('leave:detail', pk=pk)
    return redirect('leave:list')
