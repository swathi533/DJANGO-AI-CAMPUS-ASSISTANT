# 🎓 AI Campus Assistant

AI Campus Assistant is a full-stack Django application designed to streamline campus management services into a single AI-powered platform. It provides dedicated dashboards and tools for **Students**, **Faculty**, and **Administrators** to manage schedules, leave requests, announcements, events, complaints, study materials, and item recovery, integrated with a smart chatbot.

## Key Features

1. **Role-Based Authentication**: Custom dashboards and features tailored for Student, Faculty, and Admin roles.
2. **AI-Powered Chatbot**: Interactive helper powered by Google Gemini API with offline keyword-based fallback system covering 15+ campus categories.
3. **Personalized Timetables**: Weekly timetable grids grouped by days and periods.
4. **Leave Management**: Online leave applications for students and direct approval/rejection panels for department faculty.
5. **Campus Life**: Bulletins for college-wide and department notices, event registrations, and a Lost & Found portal.
6. **Academic Resources**: Share notes, syllabi, previous papers, and assignments categorized by department and semester.
7. **Complaints Portal**: Student grievance reporting and resolution tracking for admins.
8. **Real-time Notifications**: In-app alerts for status updates (leaves, events, complaints, fests).
9. **Global Search**: Search users, notices, events, files, and complaints instantly.
10. **Interactive Analytics**: Chart.js integration visualizing student demographics, complaints resolution, and registration trends.

---

## Technical Stack

- **Backend**: Django 5.x
- **Frontend**: HTML5, CSS3, Vanilla Javascript, Bootstrap 5, Bootstrap Icons
- **Database**: SQLite (default) / PostgreSQL (production-ready configuration in settings)
- **Charts & Graphs**: Chart.js (CDN-based)
- **AI Engine**: Google Gemini API

---

## Installation & Setup

Follow these steps to run the application locally on your machine:

### 1. Clone or copy the project files to your workspace directory
Make sure your project directory contains `manage.py`, `campus_assistant`, `accounts`, `dashboard`, `chatbot`, etc.

### 2. Install Python Dependencies
It is recommended to run inside a virtual environment:
```bash
python -m venv venv
venv\Scripts\activate      # On Windows
source venv/bin/activate    # On Linux/macOS

pip install -r requirements.txt
```

### 3. Setup Environment Variables (Optional)
Create a `.env` file in the root directory to set keys:
```env
DJANGO_SECRET_KEY=your-django-secret-key
GEMINI_API_KEY=your_gemini_api_key_here
DEBUG=True
```
*Note: If no `GEMINI_API_KEY` is provided, the chatbot will automatically run in high-quality offline keyword fallback mode.*

### 4. Apply Database Migrations
Create the database tables and apply default schemes:
```bash
python manage.py makemigrations accounts dashboard chatbot timetable leave announcements lost_found events study_materials complaints notifications analytics search_app
python manage.py migrate
```

### 5. Load Sample Campus Data
Run the custom management command to populate departments, student accounts, faculty members, timetables, events, and notices:
```bash
python manage.py load_sample_data
```

### 6. Start the Development Server
```bash
python manage.py runserver
```

Now open your browser and navigate to `http://127.0.0.1:8000/`.

---

## Pre-loaded User Credentials (loaded via sample data)

| User Role | Username | Password | Notes |
|---|---|---|---|
| **Admin** | `admin` | `admin123` | Full access to Django Admin and Complaints resolving |
| **Faculty** (CSE) | `prof_cs1` | `faculty123` | Department approvals, announcements |
| **Student** (CSE) | `student1` | `student123` | Active timetable (CSE Sem 3), Leave portal |
| **Student** (ECE) | `student3` | `student123` | Active timetable (ECE Sem 5) |
