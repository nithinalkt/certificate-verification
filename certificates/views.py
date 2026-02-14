from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from .models import *
from .forms import *
from .decorators import role_required

# Home View
def home(request):
    return render(request, 'certificates/home.html')

from django.shortcuts import redirect

@login_required
def dashboard_redirect(request):
    user = request.user  # Get logged-in user

    if user.role == "university":
        return redirect("university_dashboard")  # Use URL name
    elif user.role == "student":
        return redirect("student_dashboard")
    elif user.role == "company":
        return redirect("company_dashboard")
    elif user.role == "placement_cell":
        return redirect("placement_dashboard")
    else:
        return redirect("unknown_role")

# Role-Based Dashboards
@login_required
@role_required(["university"])
def university_dashboard(request):
    return render(request, "certificates/dashboards/university_dashboard.html")
from django.db.models import F, Func, Value, CharField

class Trim(Func):
    function = 'TRIM'
    output_field = CharField()
@login_required
@role_required(["student"])
def student_dashboard(request):
    student = Student.objects.get(user=request.user)
    jobs = Job.objects.all()
    applied_jobs = JobApplication.objects.filter(student=request.user).annotate(
    clean_status=Trim("status")
)

    # ✅ Normalize status values before passing to the template
    for app in applied_jobs:
        app.status = app.status.strip().lower()  

    # ✅ Handle Resume Upload
    if request.method == "POST":
        form = ResumeUploadForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Resume uploaded successfully!")
            return redirect("student_dashboard")
        else:
            messages.error(request, "Error uploading resume. Please try again.")
    else:
        form = ResumeUploadForm(instance=student)

    return render(request, "certificates/dashboards/student_dashboard.html", {
        "jobs": jobs,
        "applied_jobs": applied_jobs,
        "form": form,
        "student": student,
    })

@login_required
@role_required(["company"])
def company_dashboard(request):
    return render(request, "certificates/dashboards/company_dashboard.html")

@login_required
@role_required(["placement_cell"])
def placement_dashboard(request):
    try:
        # Get the placement cell linked to the logged-in user
        placement_cell = PlacementCell.objects.get(user=request.user)
        placement_cell_university = placement_cell.university  # Get the university

        print("Is:",placement_cell_university)

        # Retrieve students linked to the same university
        students = Student.objects.filter(university=placement_cell_university)
        companies = CustomUser.objects.filter(role="company")
        certificates = Certificate.objects.filter(university=placement_cell_university)

        # Debugging
        print("Students:", students)
        print("Companies:", companies)
        print("Certificates:", certificates)

    except PlacementCell.DoesNotExist:
        students, companies, certificates = [], [], []  # If no placement cell found

    return render(
        request, "certificates/dashboards/placement_dashboard.html",
        {"students": students, "companies": companies, "certificates": certificates}
    )


# User Login
def user_login(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("dashboard_redirect")
    else:
        form = AuthenticationForm()
    return render(request, "certificates/auth/login.html", {"form": form})


# User Registration
def register(request):
    user_form = CustomUserCreationForm()  # ✅ Initialize forms
    university_form = UniversityForm()
    student_form = StudentForm()
    company_form = CompanyForm()
    placement_form = PlacementCellForm()

    if request.method == "POST":
        user_form = CustomUserCreationForm(request.POST)
        if user_form.is_valid():
            user = user_form.save(commit=False)
            user.role = user_form.cleaned_data.get('role')

            print(f"🔥 Role before saving: {user.role}")  # Debugging
            
            user.save()

            print(f"✅ Role saved for {user.username}: {user.role}")  # Debugging confirmation

            role = user.role  # Get the saved role
            form = None

            if role == 'university':
                university = University.objects.create(user=user, name=user.username, address="Not Provided")
                print(f"✅ University Created: {university.name}, Linked User: {university.user}")

                form = UniversityForm(request.POST)
            elif role == 'student':
                form = StudentForm(request.POST)
            elif role == 'company':
                form = CompanyForm(request.POST)
            elif role == 'placement_cell':
                form = PlacementCellForm(request.POST)

            if form and form.is_valid():
                entity = form.save(commit=False)
                entity.user = user
                entity.save()
            elif role == "student":
                # ✅ Assign a default university if missing
                default_university = University.objects.first()
                if not default_university:
                    default_university = University.objects.create(name="Default University", address="N/A")

                Student.objects.create(user=user, name=user.username, email=user.email, university=default_university)

            login(request, user)
            return redirect('dashboard_redirect')

    return render(request, 'certificates/auth/register.html', {
        'user_form': user_form,
        'university_form': university_form,
        'student_form': student_form,
        'company_form': company_form,
        'placement_form': placement_form
    })


# User Logout
def user_logout(request):
    logout(request)
    return redirect('/')
# Issue Certificate (Only University)
import qrcode
import os
from django.conf import settings
from django.core.files import File
from io import BytesIO

@login_required
@role_required(["university"])
def issue_certificate(request):
    if request.method == "POST":
        form = CertificateForm(request.POST)
        if form.is_valid():
            certificate = form.save(commit=False)
            try:
                university = University.objects.get(user=request.user)
                certificate.university = university
                certificate.save()

                # ✅ Generate QR code
                qr_data = f"https://127.0.0.1:8000/verify/{certificate.certificate_hash}"  # update with your domain
                qr_img = qrcode.make(qr_data)

                # Save QR image to a Django File
                buffer = BytesIO()
                qr_img.save(buffer, format="PNG")
                filename = f"{certificate.certificate_hash}.png"
                certificate.qr_code.save(filename, File(buffer), save=True)  # Will auto-save model again

                return render(request, "certificates/issue_success.html", {"certificate": certificate})
            except University.DoesNotExist:
                return render(request, "certificates/issue_certificate.html", {
                    "form": form,
                    "error": "You must be associated with a university to issue certificates."
                })
    else:
        form = CertificateForm()
    return render(request, "certificates/issue_certificate.html", {"form": form})


import qrcode
import cv2
import numpy as np
from django.shortcuts import render, get_object_or_404
from certificates.models import Certificate

def verify_certificate(request):
    if request.method == "POST":
        certificate_hash = request.POST.get("certificate_hash")
        qr_code = request.FILES.get("qr_code")

        # 1️⃣ If user enters a certificate hash manually
        if certificate_hash:
            certificate = Certificate.objects.filter(certificate_hash=certificate_hash).first()
            if certificate:
                return render(request, "certificates/verify_result.html", {"valid": True, "certificate": certificate})
            else:
                return render(request, "certificates/verify_result.html", {"valid": False})

        # 2️⃣ If user uploads a QR code
        elif qr_code:
            try:
                # Read QR code from uploaded image
                image_array = np.asarray(bytearray(qr_code.read()), dtype=np.uint8)
                image = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
                detector = cv2.QRCodeDetector()
                decoded_text, _, _ = detector.detectAndDecode(image)

                if decoded_text:
                    hash_from_qr = decoded_text.split("/")[-1]  # Extract hash from URL
                    certificate = Certificate.objects.filter(certificate_hash=hash_from_qr).first()
                    if certificate:
                        return render(request, "certificates/verify_result.html", {"valid": True, "certificate": certificate})
            except Exception as e:
                print("QR Code Error:", e)

        # If neither hash nor valid QR code found
        return render(request, "certificates/verify_result.html", {"valid": False})

    return render(request, "certificates/verify.html")

# Blockchain-Based Certificate Verification
def verify_certificate_page(request):
    result = None
    if request.method == "POST":
        certificate_hash = request.POST.get("certificate_hash")
        try:
            block = BlockchainBlock.objects.get(certificate_hash=certificate_hash)
            result = f"Valid Certificate - Block Hash: {block.block_hash}"
        except BlockchainBlock.DoesNotExist:
            result = "Invalid Certificate - Not found in Blockchain."
    
    return render(request, "certificates/verify_certificate.html", {"result": result})

# Generate PDF Certificate
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from django.http import HttpResponse
from django.shortcuts import get_object_or_404

def generate_certificate_pdf(request, certificate_hash):
    certificate = get_object_or_404(Certificate, certificate_hash=certificate_hash)
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="Certificate_{certificate_hash}.pdf"'

    width, height = letter
    p = canvas.Canvas(response, pagesize=letter)

    # Optional border
    p.setLineWidth(4)
    p.rect(40, 40, width - 80, height - 80)

    # Header
    p.setFont("Helvetica-Bold", 24)
    p.drawCentredString(width / 2, height - 100, "Certificate of Completion")

    p.setFont("Helvetica", 14)
    p.drawCentredString(width / 2, height - 130, "This is to certify that")

    # Student Name
    p.setFont("Helvetica-Bold", 20)
    p.drawCentredString(width / 2, height - 170, certificate.student.username)

    # Body Text
    p.setFont("Helvetica", 14)
    p.drawCentredString(width / 2, height - 200, f"Registration Number: {certificate.reg_no}")
    p.drawCentredString(width / 2, height - 220, f"Department: {certificate.department}")
    p.drawCentredString(width / 2, height - 240, f"Academic Year: {certificate.academic_year}")
    p.drawCentredString(width / 2, height - 260, f"Course Name: {certificate.course_name}")
    p.drawCentredString(width / 2, height - 280, f"Join Date: {certificate.join_date} to {certificate.end_date}")
    p.drawCentredString(width / 2, height - 300, f"CGPA: {certificate.cgpa}")

    # Issuer Info
    p.setFont("Helvetica", 12)
    p.drawCentredString(width / 2, height - 340, f"Issued by: {certificate.university.user.username}")
    p.drawCentredString(width / 2, height - 360, f"Issue Date: {certificate.issue_date}")

    # QR Code at bottom-right
    try:
        qr_x = width - 200
        qr_y = 60
        p.drawInlineImage(certificate.qr_code.path, qr_x, qr_y, width=120, height=120)
    except Exception:
        p.setFont("Helvetica", 10)
        p.drawString(width - 180, 70, "QR Code Not Available")

    p.save()
    return response

@login_required
def view_certificates(request, student_id):
    student = get_object_or_404(CustomUser, id=student_id, role="student")
    certificates = Certificate.objects.filter(student=student)
    return render(request, 'certificates/view_certificates.html', {'certificates': certificates})

from django.contrib import messages

@login_required
@role_required(["placement_cell"])
def post_job(request):
    print(f"User: {request.user}, Role: {request.user.role}")  # Debugging

    placement_cell = PlacementCell.objects.filter(user=request.user).first()
    if not placement_cell:
        messages.error(request, "You are not assigned to a Placement Cell.")
        return redirect("placement_dashboard")

    if request.method == "POST":
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.placement_cell = placement_cell
            job.save()
            messages.success(request, "Job posted successfully!")
            return redirect("placement_dashboard")
        else:
            messages.error(request, "Form submission failed. Please check your inputs.")
            print("Form errors:", form.errors)  # Debugging
    else:
        form = JobForm()

    return render(request, "certificates/post_job.html", {"form": form})

@login_required
@role_required(["placement_cell"])
def view_job_applications(request):
    placement_cell = PlacementCell.objects.get(user=request.user)
    jobs = Job.objects.filter(placement_cell=placement_cell)
    applications = JobApplication.objects.filter(job__in=jobs)

    print("Jobs:", jobs)  # ✅ Debugging Jobs
    print("Applications:", applications)  # ✅ Debugging Applications

    return render(request, "certificates/job_applications.html", {"applications": applications})

@login_required
@role_required(["student"])
def apply_for_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    
    try:
        student = Student.objects.get(user=request.user)  # ✅ Get the Student instance
    except Student.DoesNotExist:
        messages.error(request, "Student profile not found.")
        return redirect("student_dashboard")

    # ✅ Check if the student has uploaded a resume
    if not student.resume:
        messages.error(request, "You must upload your resume before applying for jobs.")
        return redirect("student_dashboard")

    # ✅ Prevent duplicate applications
    if JobApplication.objects.filter(job=job, student=request.user).exists():
        messages.warning(request, "You have already applied for this job.")
    else:
        JobApplication.objects.create(job=job, student=request.user)
        messages.success(request, "Job application submitted successfully!")

    return redirect("student_dashboard")

@login_required
@role_required(["placement_cell"])
def update_application_status(request, application_id):
    application = get_object_or_404(JobApplication, id=application_id)

    if request.method == "POST":
        status = request.POST.get("status")
        reason = request.POST.get("reason", "").strip()  # ✅ Get reason from form

        if status in ["accepted", "rejected"]:
            application.status = status
            application.reason = reason  # ✅ Save reason
            application.save()
            messages.success(request, f"Application marked as {status.capitalize()} with reason: {reason}")

    return redirect("view_job_applications")

