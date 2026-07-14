import os
import random
from datetime import date, time, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from accounts.models import Department, Student, Faculty
from timetable.models import TimetableEntry
from announcements.models import Announcement
from events.models import Event, EventRegistration
from study_materials.models import StudyMaterial
from complaints.models import Complaint
from lost_found.models import LostItem, FoundItem
from notifications.models import Notification

User = get_user_model()

class Command(BaseCommand):
    help = 'Populates the database with sample campus data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Populating sample campus data...')

        # 1. Create Admin
        admin_user, created = User.objects.get_or_create(
            username='admin',
            email='admin@campus.com',
            defaults={
                'first_name': 'Campus',
                'last_name': 'Administrator',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
                'bio': 'System Administrator for AI Campus Assistant.'
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Admin user created (username: admin, password: admin123)'))

        # 2. Create Departments
        depts_info = [
            ('Computer Science & Engineering', 'CSE', 'Deals with computers, algorithms, programming and AI.'),
            ('Electronics & Communication Engineering', 'ECE', 'Focuses on communication systems, hardware circuits and IoT.'),
            ('Mechanical Engineering', 'ME', 'Covers thermo-dynamics, machinery design, fluid mechanics.'),
            ('Civil Engineering', 'CE', 'Covers structural planning, building designs and hydraulics.')
        ]
        
        departments = {}
        for name, code, desc in depts_info:
            dept, created = Department.objects.get_or_create(
                code=code,
                defaults={'name': name, 'description': desc}
            )
            departments[code] = dept
            self.stdout.write(f"Department {code} loaded.")

        # Assign heads to departments (Use Admin for head by default)
        for dept in departments.values():
            if not dept.head:
                dept.head = admin_user
                dept.save()

        # 3. Create Faculty members
        faculty_data = [
            ('prof_cs1', 'CS_FAC01', 'CSE', 'Professor', 'Artificial Intelligence', 'Ph.D. in CSE'),
            ('prof_cs2', 'CS_FAC02', 'CSE', 'Assistant Professor', 'Database Systems', 'M.Tech in IT'),
            ('prof_ec1', 'EC_FAC01', 'ECE', 'Associate Professor', 'VLSI Design', 'Ph.D. in VLSI'),
            ('prof_me1', 'ME_FAC01', 'ME', 'Assistant Professor', 'Thermodynamics', 'M.Tech in ME')
        ]
        
        faculties = []
        for username, emp_id, dept_code, desig, spec, qual in faculty_data:
            user, created = User.objects.get_or_create(
                username=username,
                email=f"{username}@campus.com",
                defaults={
                    'first_name': f"Prof. {username.split('_')[1].upper()}",
                    'last_name': 'Faculty',
                    'role': 'faculty',
                    'phone': '9876543210',
                    'bio': f"Specialist in {spec} with {qual}."
                }
            )
            if created:
                user.set_password('faculty123')
                user.save()
                
            faculty, created = Faculty.objects.get_or_create(
                employee_id=emp_id,
                defaults={
                    'user': user,
                    'department': departments[dept_code],
                    'designation': desig,
                    'specialization': spec,
                    'qualification': qual,
                    'experience_years': random.randint(3, 15)
                }
            )
            faculties.append(faculty)
            self.stdout.write(f"Faculty {username} loaded.")

        # 4. Create Students
        student_data = [
            ('student1', 'CSE_ST01', 'CSE', 3, 'A', 2023, 8.5),
            ('student2', 'CSE_ST02', 'CSE', 3, 'A', 2023, 7.8),
            ('student3', 'ECE_ST01', 'ECE', 5, 'B', 2022, 9.1),
            ('student4', 'ME_ST01', 'ME', 1, 'A', 2024, 7.2)
        ]
        
        students = []
        for username, enroll, dept_code, sem, sec, yr, gpa in student_data:
            user, created = User.objects.get_or_create(
                username=username,
                email=f"{username}@campus.com",
                defaults={
                    'first_name': f"Student_{username[-1]}",
                    'last_name': 'LastName',
                    'role': 'student',
                    'phone': '9988776655',
                    'bio': 'Enthusiastic engineering student.'
                }
            )
            if created:
                user.set_password('student123')
                user.save()
                
            student, created = Student.objects.get_or_create(
                enrollment_number=enroll,
                defaults={
                    'user': user,
                    'department': departments[dept_code],
                    'semester': sem,
                    'section': sec,
                    'year_of_admission': yr,
                    'cgpa': gpa
                }
            )
            students.append(student)
            self.stdout.write(f"Student {username} loaded.")

        # 5. Create Timetable Entries (Monday to Friday, Period 1 & 2 for CSE Semester 3)
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
        subjects = ['Operating Systems', 'Data Structures', 'Analog Circuits', 'Mathematics III', 'Python Programming']
        rooms = ['Block-A Room 101', 'Block-A Room 102', 'Lab 3', 'Seminar Hall B', 'Block-C Lab 1']
        
        cse_fac = faculties[0].user # CSE Prof
        cse_dept = departments['CSE']
        
        for i, day in enumerate(days):
            # Period 1
            TimetableEntry.objects.get_or_create(
                department=cse_dept,
                semester=3,
                section='A',
                day=day,
                period=1,
                defaults={
                    'subject': subjects[i % len(subjects)],
                    'faculty': cse_fac,
                    'room': rooms[i % len(rooms)],
                    'time_start': time(9, 30),
                    'time_end': time(10, 30)
                }
            )
            # Period 2
            TimetableEntry.objects.get_or_create(
                department=cse_dept,
                semester=3,
                section='A',
                day=day,
                period=2,
                defaults={
                    'subject': subjects[(i+1) % len(subjects)],
                    'faculty': faculties[1].user, # Other CSE fac
                    'room': rooms[(i+1) % len(rooms)],
                    'time_start': time(10, 45),
                    'time_end': time(11, 45)
                }
            )
        self.stdout.write("Timetable entries loaded.")

        # 6. Create Announcements
        Announcement.objects.get_or_create(
            title='Welcome to Autumn Semester 2026!',
            defaults={
                'content': 'We are pleased to welcome all students back to campus. Classes start on Monday. '
                           'Please make sure your registrations are complete and carry your campus ID cards at all times.',
                'category': 'college',
                'priority': 'high',
                'created_by': admin_user,
                'is_pinned': True,
                'is_active': True
            }
        )
        
        Announcement.objects.get_or_create(
            title='CSE Mid-Sem Exam Schedule Released',
            defaults={
                'content': 'The mid-semester examinations for CSE students (all semesters) will commence from next Monday. '
                           'The detailed exam timetable has been updated in the notice boards and study materials portal.',
                'category': 'exam',
                'priority': 'urgent',
                'department': cse_dept,
                'created_by': faculties[0].user,
                'is_pinned': False,
                'is_active': True
            }
        )
        self.stdout.write("Sample announcements loaded.")

        # 7. Create Events
        event1, created = Event.objects.get_or_create(
            title='TECHNOVA 2026 - Annual Tech Fest',
            defaults={
                'description': 'Join the biggest technological festival of our college featuring coding contests, '
                               'robo-wars, paper presentations, and hackathons. Cash prizes worth 1.5 Lakhs to be won!',
                'event_type': 'tech',
                'date': timezone.now().date() + timedelta(days=15),
                'time_start': time(9, 0),
                'time_end': time(17, 30),
                'venue': 'Main Auditorium & Seminar Halls',
                'organizer': admin_user,
                'max_participants': 200,
                'registration_deadline': timezone.now().date() + timedelta(days=12),
                'is_active': True
            }
        )
        
        event2, created = Event.objects.get_or_create(
            title='AI & Machine Learning Seminar',
            defaults={
                'description': 'A specialized guest seminar by research scientists on the advancements in LLMs and Neural Networks.',
                'event_type': 'seminar',
                'date': timezone.now().date() + timedelta(days=5),
                'time_start': time(11, 0),
                'time_end': time(13, 0),
                'venue': 'Block A Central Seminar Hall',
                'organizer': faculties[0].user,
                'max_participants': 80,
                'registration_deadline': timezone.now().date() + timedelta(days=4),
                'is_active': True
            }
        )
        self.stdout.write("Sample events loaded.")

        # Register students for event
        EventRegistration.objects.get_or_create(event=event2, user=students[0].user)
        EventRegistration.objects.get_or_create(event=event2, user=students[1].user)
        self.stdout.write("Sample event registrations loaded.")

        # 8. Create Complaints
        Complaint.objects.get_or_create(
            subject='Projector in Room A-102 not working',
            defaults={
                'description': 'The projector in Room A-102 has a display flicker and screen is blurry. Lectures cannot be taken properly.',
                'category': 'infrastructure',
                'status': 'open',
                'priority': 'medium',
                'submitted_by': students[0].user
            }
        )
        
        Complaint.objects.get_or_create(
            subject='WiFi network unreachable in Block C Lab',
            defaults={
                'description': 'The internet wifi connectivity drops frequently in the computing labs of Block C. Please check the router settings.',
                'category': 'infrastructure',
                'status': 'in_progress',
                'priority': 'high',
                'submitted_by': students[1].user,
                'assigned_to': admin_user
            }
        )
        self.stdout.write("Sample complaints loaded.")

        # 9. Lost & Found Items
        LostItem.objects.get_or_create(
            title='Black Leather Wallet',
            defaults={
                'description': 'Lost a black leather wallet containing campus ID card and bus pass. Lost near the canteen area.',
                'category': 'accessories',
                'location': 'Canteen / Cafeteria',
                'date_lost': timezone.now().date() - timedelta(days=2),
                'reported_by': students[0].user,
                'status': 'lost',
                'contact_info': '9988776655'
            }
        )
        
        FoundItem.objects.get_or_create(
            title='Scientific Calculator (Casio fx-991EX)',
            defaults={
                'description': 'Found a Casio fx-991EX calculator in the Class A-101. Kept safe at the department office desk.',
                'category': 'electronics',
                'location': 'Block-A Room 101',
                'date_found': timezone.now().date() - timedelta(days=1),
                'reported_by': faculties[1].user,
                'status': 'unclaimed',
                'contact_info': 'CSE Department Office'
            }
        )
        self.stdout.write("Sample Lost & Found items loaded.")

        # 10. Study Materials placeholder entry
        StudyMaterial.objects.get_or_create(
            title='Lecture 1: Operating System Fundamentals',
            defaults={
                'description': 'Introduction to OS services, process control blocks and context switching.',
                'subject': 'Operating Systems',
                'department': cse_dept,
                'semester': 3,
                'material_type': 'notes',
                'uploaded_by': faculties[0].user,
                'downloads': 15
            }
        )
        self.stdout.write("Sample study materials loaded.")

        self.stdout.write(self.style.SUCCESS('Successfully loaded all campus sample data!'))
