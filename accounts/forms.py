from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from .models import Student, Faculty, Department

User = get_user_model()

class StudentRegistrationForm(forms.ModelForm):
    username = forms.CharField(max_length=150, help_text="Required. Letters, digits and @/./+/-/_ only.")
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    password = forms.CharField(widget=forms.PasswordInput())
    confirm_password = forms.CharField(widget=forms.PasswordInput())
    
    # Student specific fields
    department = forms.ModelChoiceField(queryset=Department.objects.all())
    enrollment_number = forms.CharField(max_length=20)
    semester = forms.IntegerField(min_value=1, max_value=8, initial=1)
    section = forms.CharField(max_length=5, required=False)
    year_of_admission = forms.IntegerField()

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'phone', 'date_of_birth']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_enrollment_number(self):
        enroll = self.cleaned_data.get('enrollment_number')
        if Student.objects.filter(enrollment_number=enroll).exists():
            raise forms.ValidationError("Student with this Enrollment Number already exists.")
        return enroll

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        user.role = 'student'
        if commit:
            user.save()
            Student.objects.create(
                user=user,
                department=self.cleaned_data['department'],
                enrollment_number=self.cleaned_data['enrollment_number'],
                semester=self.cleaned_data['semester'],
                section=self.cleaned_data['section'],
                year_of_admission=self.cleaned_data['year_of_admission']
            )
        return user

class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput())

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone', 'profile_picture', 'date_of_birth', 'bio']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'bio': forms.Textarea(attrs={'rows': 3}),
        }

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['semester', 'section']
