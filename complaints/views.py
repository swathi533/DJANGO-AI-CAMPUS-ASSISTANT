from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Complaint
from .forms import ComplaintForm, ComplaintResolutionForm
from notifications.models import create_notification
from accounts.models import User

@login_required
def complaint_list(request):
    user = request.user
    complaints = Complaint.objects.all()
    
    # Filter based on role
    if user.role == 'student':
        complaints = complaints.filter(submitted_by=user)
        
    # Status filter
    status_filter = request.GET.get('status', 'all')
    if status_filter in ['open', 'in_progress', 'resolved', 'closed']:
        complaints = complaints.filter(status=status_filter)
        
    paginator = Paginator(complaints, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'complaints/complaint_list.html', {
        'page_obj': page_obj,
        'status_filter': status_filter
    })

@login_required
def complaint_create(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST, request.FILES)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.submitted_by = request.user
            complaint.status = 'open'
            complaint.save()
            
            # Notify admins
            admins = User.objects.filter(role='admin')
            for admin in admins:
                create_notification(
                    user=admin,
                    title="New Complaint Filed",
                    message=f"Student {request.user.get_full_name() or request.user.username} filed a complaint: {complaint.subject}",
                    notification_type='danger',
                    link=f"/complaints/{complaint.id}/",
                    icon='bi-chat-square-text-fill'
                )
                
            messages.success(request, "Complaint submitted successfully. We will address it shortly.")
            return redirect('complaints:list')
        else:
            messages.error(request, "Failed to submit complaint. Please check your fields.")
    else:
        form = ComplaintForm()
    return render(request, 'complaints/complaint_form.html', {'form': form})

@login_required
def complaint_detail(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)
    user = request.user
    
    # Permission check: owner, admin or assigned faculty
    if user.role == 'student' and complaint.submitted_by != user:
        messages.error(request, "Permission denied.")
        return redirect('complaints:list')
        
    resolution_form = None
    if user.role in ['admin', 'faculty']:
        resolution_form = ComplaintResolutionForm(instance=complaint)
        
    return render(request, 'complaints/complaint_detail.html', {
        'complaint': complaint,
        'resolution_form': resolution_form
    })

@login_required
def complaint_resolve(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)
    user = request.user
    
    if user.role not in ['admin', 'faculty']:
        messages.error(request, "Permission denied.")
        return redirect('complaints:list')
        
    if request.method == 'POST':
        form = ComplaintResolutionForm(request.POST, instance=complaint)
        if form.is_valid():
            updated_complaint = form.save()
            
            # Notify student
            create_notification(
                user=updated_complaint.submitted_by,
                title="Complaint Status Updated",
                message=f"Your complaint '{updated_complaint.subject}' has been updated to: {updated_complaint.get_status_display()}.",
                notification_type='info',
                link=f"/complaints/{updated_complaint.id}/",
                icon='bi-chat-square-text'
            )
            
            messages.success(request, "Complaint status/resolution updated successfully.")
            return redirect('complaints:detail', pk=pk)
    return redirect('complaints:list')
