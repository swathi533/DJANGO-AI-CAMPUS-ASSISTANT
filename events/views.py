from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.core.paginator import Paginator
from .models import Event, EventRegistration
from .forms import EventForm
from notifications.models import create_notification
from accounts.models import User

@login_required
def event_list(request):
    events = Event.objects.filter(is_active=True)
    
    # Filter by type
    event_type = request.GET.get('type', 'all')
    if event_type != 'all':
        events = events.filter(event_type=event_type)
        
    paginator = Paginator(events, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get user registrations
    user_registrations = EventRegistration.objects.filter(user=request.user).values_list('event_id', flat=True)
    
    return render(request, 'events/event_list.html', {
        'page_obj': page_obj,
        'selected_type': event_type,
        'event_types': Event.EVENT_TYPES,
        'user_registrations': user_registrations,
    })

@login_required
def event_detail(request, pk):
    event = get_object_or_404(Event, pk=pk)
    is_registered = EventRegistration.objects.filter(event=event, user=request.user).exists()
    registrations = event.registrations.all().select_related('user')
    
    # Check registration eligibility
    is_open = True
    if event.registration_deadline and event.registration_deadline < timezone.now().date():
        is_open = False
    if event.max_participants > 0 and event.registered_count >= event.max_participants:
        is_open = False
        
    return render(request, 'events/event_detail.html', {
        'event': event,
        'is_registered': is_registered,
        'is_open': is_open,
        'registrations': registrations
    })

@login_required
def event_create(request):
    if request.user.role not in ['faculty', 'admin']:
        messages.error(request, "Permission denied. Only faculty or admin can create events.")
        return redirect('events:list')
        
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()
            
            # Send notifications to all students
            students = User.objects.filter(role='student')
            for student in students:
                create_notification(
                    user=student,
                    title="New Event Announced!",
                    message=f"Register now for '{event.title}' scheduled on {event.date}.",
                    notification_type='event',
                    link=f"/events/{event.id}/",
                    icon='bi-calendar-event'
                )
                
            messages.success(request, "Event created successfully.")
            return redirect('events:list')
        else:
            messages.error(request, "Error creating event. Please correct the fields.")
    else:
        form = EventForm()
    return render(request, 'events/event_form.html', {'form': form, 'action': 'Create'})

@login_required
def event_edit(request, pk):
    event = get_object_or_404(Event, pk=pk)
    
    # Permission check: organizer or admin
    if request.user != event.organizer and request.user.role != 'admin':
        messages.error(request, "Permission denied.")
        return redirect('events:list')
        
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, "Event updated successfully.")
            return redirect('events:detail', pk=pk)
    else:
        form = EventForm(instance=event)
    return render(request, 'events/event_form.html', {'form': form, 'action': 'Edit'})

@login_required
def event_register(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == 'POST':
        registration_qs = EventRegistration.objects.filter(event=event, user=request.user)
        
        if registration_qs.exists():
            # Unregister
            registration_qs.delete()
            messages.success(request, f"Unregistered from '{event.title}' successfully.")
        else:
            # Check deadline and max participants
            if event.registration_deadline and event.registration_deadline < timezone.now().date():
                messages.error(request, "Failed to register. Deadline has passed.")
                return redirect('events:detail', pk=pk)
                
            if event.max_participants > 0 and event.registered_count >= event.max_participants:
                messages.error(request, "Failed to register. Registration limit reached.")
                return redirect('events:detail', pk=pk)
                
            EventRegistration.objects.create(event=event, user=request.user)
            messages.success(request, f"Registered for '{event.title}' successfully!")
            
            # Send ticket/confirmation notification
            create_notification(
                user=request.user,
                title="Event Registration Confirmed",
                message=f"You have registered successfully for '{event.title}'. See you at {event.venue} on {event.date} at {event.time_start}.",
                notification_type='event',
                link=f"/events/{event.id}/",
                icon='bi-ticket-detailed'
            )
            
    return redirect('events:detail', pk=pk)

@login_required
def event_delete(request, pk):
    event = get_object_or_404(Event, pk=pk)
    
    # Permission check
    if request.user != event.organizer and request.user.role != 'admin':
        messages.error(request, "Permission denied.")
        return redirect('events:list')
        
    if request.method == 'POST':
        event.delete()
        messages.success(request, "Event deleted successfully.")
    return redirect('events:list')
