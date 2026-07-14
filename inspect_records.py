import os
import django
from pathlib import Path

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campus_assistant.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.models import Department, Student, Faculty
from timetable.models import TimetableEntry
from announcements.models import Announcement
from events.models import Event, EventRegistration
from study_materials.models import StudyMaterial
from complaints.models import Complaint
from lost_found.models import LostItem, FoundItem
from notifications.models import Notification

User = get_user_model()

print("AI Campus Assistant Database Records Summary:")
print("---------------------------------------------")
print(f"Users: {User.objects.count()}")
print(f"Departments: {Department.objects.count()}")
print(f"Students: {Student.objects.count()}")
print(f"Faculty: {Faculty.objects.count()}")
print(f"Timetable Entries: {TimetableEntry.objects.count()}")
print(f"Announcements: {Announcement.objects.count()}")
print(f"Events: {Event.objects.count()}")
print(f"Event Registrations: {EventRegistration.objects.count()}")
print(f"Study Materials: {StudyMaterial.objects.count()}")
print(f"Complaints: {Complaint.objects.count()}")
print(f"Lost Items: {LostItem.objects.count()}")
print(f"Found Items: {FoundItem.objects.count()}")
print(f"Notifications: {Notification.objects.count()}")

print("\nDetail of Departments:")
for dept in Department.objects.all():
    print(f"- {dept.name} ({dept.code}), Head: {dept.head}")

print("\nDetail of Users & Roles:")
for u in User.objects.all():
    print(f"- {u.username}: Name={u.get_full_name()}, Role={u.get_role_display_name() if hasattr(u, 'get_role_display_name') else u.role}")
