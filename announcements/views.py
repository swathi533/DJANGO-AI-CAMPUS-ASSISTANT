from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Announcement
from .forms import AnnouncementForm
from notifications.models import create_notification
from accounts.models import User, Student

@login_required
def announcement_list(request):
    announcements = Announcement.objects.filter(is_active=True)
    
    # Filter by category
    category_filter = request.GET.get('category', 'all')
    if category_filter != 'all':
        announcements = announcements.filter(category=category_filter)
        
    paginator = Paginator(announcements, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'announcements/announcement_list.html', {
        'page_obj': page_obj,
        'category_filter': category_filter,
        'categories': Announcement.CATEGORY_CHOICES
    })

@login_required
def announcement_detail(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk)
    return render(request, 'announcements/announcement_detail.html', {'announcement': announcement})

@login_required
def announcement_create(request):
    if request.user.role not in ['faculty', 'admin']:
        messages.error(request, "Permission denied. Only faculty or admin can publish announcements.")
        return redirect('announcements:list')
        
    if request.method == 'POST':
        form = AnnouncementForm(request.POST, request.FILES)
        if form.is_valid():
            announcement = form.save(commit=False)
            announcement.created_by = request.user
            announcement.save()
            
            # Send Notification to target audience
            # If department specific, notify students of that dept. Else notify all students.
            target_users = User.objects.filter(role='student')
            if announcement.department:
                target_users = target_users.filter(student_profile__department=announcement.department)
                
            for target_user in target_users:
                create_notification(
                    user=target_user,
                    title="New Announcement Published",
                    message=f"A new notice has been posted: {announcement.title}",
                    notification_type='announcement',
                    link=f"/announcements/{announcement.id}/",
                    icon='bi-megaphone'
                )
                
            messages.success(request, "Announcement published successfully.")
            return redirect('announcements:list')
        else:
            messages.error(request, "Error creating announcement. Please verify the form.")
    else:
        form = AnnouncementForm()
    return render(request, 'announcements/announcement_form.html', {'form': form, 'action': 'Publish'})

@login_required
def announcement_edit(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk)
    
    # Permission check: created_by or admin
    if request.user != announcement.created_by and request.user.role != 'admin':
        messages.error(request, "Permission denied.")
        return redirect('announcements:list')
        
    if request.method == 'POST':
        form = AnnouncementForm(request.POST, request.FILES, instance=announcement)
        if form.is_valid():
            form.save()
            messages.success(request, "Announcement updated successfully.")
            return redirect('announcements:detail', pk=pk)
    else:
        form = AnnouncementForm(instance=announcement)
    return render(request, 'announcements/announcement_form.html', {'form': form, 'action': 'Edit'})

@login_required
def announcement_delete(request, pk):
    announcement = get_object_or_404(Announcement, pk=pk)
    
    # Permission check
    if request.user != announcement.created_by and request.user.role != 'admin':
        messages.error(request, "Permission denied.")
        return redirect('announcements:list')
        
    if request.method == 'POST':
        announcement.delete()
        messages.success(request, "Announcement deleted successfully.")
    return redirect('announcements:list')
