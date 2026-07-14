"""
URL configuration for AI Campus Assistant project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Customize Django admin site
admin.site.site_header = '🎓 AI Campus Assistant Admin'
admin.site.site_title = 'Campus Assistant Admin'
admin.site.index_title = 'Campus Management'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('dashboard.urls')),
    path('accounts/', include('accounts.urls')),
    path('chatbot/', include('chatbot.urls')),
    path('timetable/', include('timetable.urls')),
    path('leave/', include('leave.urls')),
    path('announcements/', include('announcements.urls')),
    path('lost-found/', include('lost_found.urls')),
    path('events/', include('events.urls')),
    path('study-materials/', include('study_materials.urls')),
    path('complaints/', include('complaints.urls')),
    path('notifications/', include('notifications.urls')),
    path('analytics/', include('analytics.urls')),
    path('search/', include('search_app.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
