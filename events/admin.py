from django.contrib import admin
from .models import Event, EventRegistration

class EventAdmin(admin.ModelAdmin):
    list_display = ['title', 'event_type', 'date', 'venue', 'organizer', 'registered_count', 'is_active']
    list_filter = ['event_type', 'date', 'is_active']
    search_fields = ['title', 'description', 'venue']

class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ['event', 'user', 'registered_at']
    list_filter = ['event', 'registered_at']
    search_fields = ['user__username', 'event__title']

admin.site.register(Event, EventAdmin)
admin.site.register(EventRegistration, EventRegistrationAdmin)
