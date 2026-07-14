from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.contrib import messages
from .models import Notification

@login_required
def notification_list(request):
    notifications = request.user.notifications.all()
    filter_type = request.GET.get('filter', 'all')
    
    if filter_type == 'unread':
        notifications = notifications.filter(is_read=False)
    elif filter_type == 'read':
        notifications = notifications.filter(is_read=True)
        
    paginator = Paginator(notifications, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'notifications/notification_list.html', {
        'page_obj': page_obj,
        'filter_type': filter_type
    })

@login_required
def mark_as_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save()
    if notification.link:
        return redirect(notification.link)
    return redirect('notifications:list')

@login_required
def mark_all_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    messages.success(request, "All notifications marked as read.")
    return redirect('notifications:list')

@login_required
def unread_count_api(request):
    unread = request.user.notifications.filter(is_read=False)
    count = unread.count()
    # Also return recent 5 unread notifications details for dropdown
    recent = []
    for n in unread[:5]:
        recent.append({
            'id': n.id,
            'title': n.title,
            'message': n.message[:60] + '...' if len(n.message) > 60 else n.message,
            'icon': n.icon,
            'type': n.notification_type,
            'link': n.link or '#',
            'created_at': n.created_at.strftime('%b %d, %H:%M')
        })
    return JsonResponse({'count': count, 'notifications': recent})
