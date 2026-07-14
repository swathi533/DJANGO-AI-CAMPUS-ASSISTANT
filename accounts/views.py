from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import View
from .forms import StudentRegistrationForm, LoginForm, UserProfileForm, StudentProfileForm
from .models import Student, Faculty, Department

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Registration successful for {user.username}. You can now login.")
            return redirect('accounts:login')
        else:
            messages.error(request, "Registration failed. Please correct the errors below.")
    else:
        form = StudentRegistrationForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.first_name or user.username}!")
                return redirect('dashboard:home')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Please enter valid credentials.")
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('accounts:login')

@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        user_form = UserProfileForm(request.POST, request.FILES, instance=user)
        student_form = None
        
        if user.role == 'student':
            student_profile = getattr(user, 'student_profile', None)
            if student_profile:
                student_form = StudentProfileForm(request.POST, instance=student_profile)
                
        if user_form.is_valid() and (student_form is None or student_form.is_valid()):
            user_form.save()
            if student_form:
                student_form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please correct the errors in the form.")
    else:
        user_form = UserProfileForm(instance=user)
        student_form = None
        if user.role == 'student':
            student_profile = getattr(user, 'student_profile', None)
            if student_profile:
                student_form = StudentProfileForm(instance=student_profile)
                
    context = {
        'user_form': user_form,
        'student_form': student_form,
    }
    return render(request, 'accounts/profile.html', context)

def forgot_password_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        messages.info(request, f"If an account exists with {email}, a password reset link has been sent (Console backend).")
        return redirect('accounts:login')
    return render(request, 'accounts/forgot_password.html')
