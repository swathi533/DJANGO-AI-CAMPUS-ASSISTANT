import os
from django.conf import settings

try:
    from google import genai
    _GEMINI_PACKAGE = 'genai'
except ImportError:
    genai = None
    _GEMINI_PACKAGE = None


def get_ai_response(user_message, user=None):
    """Get response from Gemini API or fallback search."""
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if api_key and genai is not None:
        try:
            response_text = _get_gemini_response(api_key, user_message)
            if response_text:
                return response_text
        except Exception:
            pass  # Fallback to local keyword system if API fails or quota exceeded

    return get_fallback_response(user_message)


def _get_gemini_response(api_key, prompt):
    if _GEMINI_PACKAGE == 'genai':
        client = genai.Client(api_key=api_key)
        try:
            response = client.models.generate_content(
                model='gemini-pro',
                contents=prompt,
            )
            return getattr(response, 'text', None) or str(response)
        finally:
            try:
                client.close()
            except Exception:
                pass
    return None


def get_fallback_response(message):
    message_lower = message.lower()

    # 15+ keyword-based responses
    responses = {
        ('library', 'books', 'reading room'):
            "📚 **Library Info**:\nThe central library is open from 8:00 AM to 8:00 PM on weekdays, and 9:00 AM to 4:00 PM on Saturdays. "
            "Students can borrow up to 4 books at a time for a duration of 14 days. Renewal can be done online or at the circulation desk.",

        ('hostel', 'accommodation', 'mess', 'room'):
            "🏢 **Hostel & Housing**:\nSeparate hostel facilities are available for boys and girls inside the campus. "
            "Rooms are allocated on a twin-sharing basis. Mess serves vegetarian and non-vegetarian food. For hostel admissions or grievances, "
            "please contact the Warden Office located in the A-Block Ground Floor.",

        ('exam', 'test', 'result', 'grading'):
            "📝 **Exams & Academic Calendar**:\nMid-semester exams are usually conducted in October (odd sem) and March (even sem). "
            "End-semester exams happen in December and May. You can view your exam timetable under the 'Timetable' tab, and grades will be published in the Student Portal.",

        ('placement', 'job', 'career', 'recruit'):
            "💼 **Placements & Internships**:\nThe Training and Placement Cell (T&P Cell) organizes campus recruitment drives. "
            "Over 150 companies visit campus annually. The average package is 6.5 LPA, with the highest package reaching 28 LPA. "
            "Register at the T&P Portal in your final/pre-final year.",

        ('sports', 'gym', 'football', 'cricket', 'basketball'):
            "⚽ **Sports & Fitness**:\nWe have a state-of-the-art sports complex with facilities for Football, Cricket, Basketball, Badminton, and Table Tennis. "
            "The indoor gymnasium is open daily from 6:00 AM to 9:00 AM and 4:30 PM to 8:30 PM.",

        ('canteen', 'food', 'cafeteria'):
            "🍔 **Canteen & Cafeteria**:\nOur campus features a main cafeteria and three food kiosks. "
            "The canteen provides hygiene-certified breakfast, lunch, and snacks at subsidized prices. Timings: 7:30 AM to 7:00 PM.",

        ('wifi', 'internet', 'network', 'login'):
            "📶 **WiFi & Campus Network**:\nHigh-speed WiFi is available throughout the academic block and hostels. "
            "To connect, choose the 'Campus-WiFi' network and enter your roll number and security portal password.",

        ('scholarship', 'financial aid', 'fee waiver'):
            "💰 **Scholarships**:\nVarious government and institutional scholarships are available: "
            "Merit Scholarship (top 5% of class), Merit-cum-Means Scholarship, and sports quota waivers. Contact the Admin Block Window-3 for applications.",

        ('transport', 'bus', 'shuttle', 'route'):
            "🚌 **Campus Transport**:\nCollege buses ply on 8 main routes across the city. "
            "Buses depart the campus at 4:45 PM daily. You can apply for a bus pass at the finance desk in the admin block.",

        ('syllabus', 'course', 'curriculum'):
            "📖 **Syllabus & Course Structure**:\nYou can download course notes, assignment briefs, and syllabi from the 'Study Materials' section of this portal. "
            "Please filter by your department and semester to find materials.",

        ('rules', 'regulation', 'attendance policy', 'ragging'):
            "⚠️ **Rules & Regulations**:\n1. A minimum of 75% attendance is mandatory to sit for end-semester exams. "
            "2. The campus is strictly anti-ragging. Any instance should be immediately reported to the Anti-Ragging Committee or submitted via the 'Complaint Portal'. "
            "3. Carrying ID cards is compulsory.",

        ('fee', 'payment', 'tuition'):
            "💳 **Fee Payment**:\nTuition and hostel fees must be paid online via the college payment gateway before the start of each semester. "
            "Late fees apply after the first week of classes. Receipts can be generated from the accounts section.",

        ('admission', 'apply', 'intake'):
            "🎓 **Admissions**:\nAdmissions are processed annually based on merit and entrance exam scores. "
            "Applications open in May. For more information, visit the official college website or contact the admissions helpdesk at info@college.edu.",

        ('department', 'computer science', 'mechanical', 'electrical', 'civil'):
            "🏫 **Academic Departments**:\nWe offer engineering and management programs in CSE, ECE, EEE, ME, Civil Engineering, and MBA. "
            "Each department has dedicated labs, computing centers, and specialized seminar halls.",

        ('event', 'symposium', 'fest'):
            "🎉 **Campus Events & Fests**:\nOur annual national cultural fest 'AURA' is held in February, and the tech fest 'TECHNOVA' takes place in October. "
            "You can view, register, and track all upcoming events under the 'Events' section of this dashboard."
    }

    for keywords, response_text in responses.items():
        if any(kw in message_lower for kw in keywords):
            return response_text

    return (
        "Hello! I am your AI Campus Assistant. You can ask me questions about:\n"
        "- Library timings & lending rules\n"
        "- Hostel accommodations & mess timings\n"
        "- Exam schedules & grading system\n"
        "- WiFi connectivity & login issues\n"
        "- Scholarships & fee payments\n"
        "- Bus routes & transport schedules\n"
        "- Placement details & fests\n\n"
        "How can I help you today?"
    )
