from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, University, Student, Company, PlacementCell, Certificate, Job

class CustomUserCreationForm(UserCreationForm):
    role = forms.ChoiceField(choices=CustomUser.ROLE_CHOICES, widget=forms.Select(attrs={"class": "form-control"}))

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password1', 'password2', 'role']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'password1': forms.PasswordInput(attrs={'class': 'form-control'}),
            'password2': forms.PasswordInput(attrs={'class': 'form-control'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = self.cleaned_data['role']  # ✅ Ensure role is assigned
        if commit:
            user.save()
            print(f"✅ User {user.username} saved with role: {user.role}")  # Debugging
        return user


class UniversityForm(forms.ModelForm):
    class Meta:
        model = University
        fields = ['name', 'address']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'email', 'university']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'university': forms.Select(attrs={'class': 'form-control'}),
        }

class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }

class PlacementCellForm(forms.ModelForm):
    class Meta:
        model = PlacementCell
        fields = ['university']
        widgets = {
            'university': forms.Select(attrs={'class': 'form-control'}),
        }

class CertificateForm(forms.ModelForm):
    student = forms.ModelChoiceField(
        queryset=CustomUser.objects.filter(role="student"),
        widget=forms.Select(attrs={"class": "form-control"})
    )

    class Meta:
        model = Certificate
        fields = ['student', 'university', 'course_name', 'department', 'academic_year', 'reg_no', 'join_date', 'end_date', 'cgpa']
        widgets = {
            'university': forms.Select(attrs={'class': 'form-control'}),
            'course_name': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.TextInput(attrs={'class': 'form-control'}),
            'academic_year': forms.TextInput(attrs={'class': 'form-control'}),
            'reg_no': forms.TextInput(attrs={'class': 'form-control'}),
            'join_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'cgpa': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
        }

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ["title", "description", "company"]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'company': forms.Select(attrs={'class': 'form-control'}),
        }

class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["resume"]
        widgets = {
            'resume': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }
