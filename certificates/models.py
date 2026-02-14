from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission
import hashlib
import qrcode
from io import BytesIO
from django.core.files.base import ContentFile
from django.urls import reverse

# Custom User Model
class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ("university", "University"),
        ("student", "Student"),
        ("company", "Company"),
        ("placement_cell", "Placement Cell"),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="student")

    groups = models.ManyToManyField(Group, related_name="customuser_groups", blank=True)
    user_permissions = models.ManyToManyField(Permission, related_name="customuser_permissions", blank=True)

# University Model
class University(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    address = models.TextField()

    def __str__(self):
        return self.name

# Student Model
class Student(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    university = models.ForeignKey(University, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    resume = models.FileField(upload_to="resumes/", blank=True, null=True)  # ✅ Resume field


    def __str__(self):
        return self.name

# Company Model
class Company(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

# Placement Cell Model
class PlacementCell(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    university = models.ForeignKey(University, on_delete=models.CASCADE)

# Blockchain Block Model
class BlockchainBlock(models.Model):
    index = models.IntegerField(unique=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    certificate_hash = models.CharField(max_length=64, unique=True)
    previous_hash = models.CharField(max_length=64)
    block_hash = models.CharField(max_length=64, unique=True)

    def __str__(self):
        return f"Block {self.index} - {self.block_hash}"

class Certificate(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="student_certificates")
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name="issued_certificates")
    course_name = models.CharField(max_length=255)
    department = models.CharField(max_length=255)
    academic_year = models.CharField(max_length=20)
    reg_no = models.CharField(max_length=50, unique=True)
    join_date = models.DateField()
    end_date = models.DateField()
    cgpa = models.FloatField()
    issue_date = models.DateField(auto_now_add=True)
    certificate_hash = models.CharField(max_length=64, blank=True, unique=True)
    blockchain_hash = models.CharField(max_length=64, blank=True, unique=True)
    qr_code = models.ImageField(upload_to="qrcodes/", blank=True)

    def save(self, *args, **kwargs):
        if not self.certificate_hash:
            # Generate unique certificate hash
            hash_data = f"{self.student.username}{self.university.user.username}{self.course_name}{self.department}{self.academic_year}{self.reg_no}{self.join_date}{self.end_date}{self.cgpa}{self.issue_date}"
            self.certificate_hash = hashlib.sha256(hash_data.encode()).hexdigest()

        # Ensure the blockchain block is created only if it doesn't exist
        existing_block = BlockchainBlock.objects.filter(certificate_hash=self.certificate_hash).first()
        if not existing_block:
            last_block = BlockchainBlock.objects.last()
            previous_hash = last_block.block_hash if last_block else "0"

            block = BlockchainBlock.objects.create(
                index=last_block.index + 1 if last_block else 1,
                certificate_hash=self.certificate_hash,
                previous_hash=previous_hash,
                block_hash=self.hash_block(self.certificate_hash, previous_hash)
            )
            self.blockchain_hash = block.block_hash

        # Generate QR Code dynamically
        qr_url = reverse("verify_certificate", kwargs={"certificate_hash": self.certificate_hash})
        full_qr_url = f"http://127.0.0.1:8000{qr_url}"  # Change this based on deployment
        qr = qrcode.make(full_qr_url)
        qr_io = BytesIO()
        qr.save(qr_io, format="PNG")
        self.qr_code.save(f"qr_{self.certificate_hash}.png", ContentFile(qr_io.getvalue()), save=False)

        super().save(*args, **kwargs)

    @staticmethod
    def hash_block(certificate_hash, previous_hash):
        block_data = f"{certificate_hash}{previous_hash}"
        return hashlib.sha256(block_data.encode()).hexdigest()

    def __str__(self):
        return f"Certificate for {self.student.username} - {self.course_name}"

class Job(models.Model):
    placement_cell = models.ForeignKey(PlacementCell, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    description = models.TextField()
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    posted_on = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class JobApplication(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE)  # Changed from Student to CustomUser
    applied_on = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")  # Added status field
    reason = models.TextField(blank=True, null=True)  # ✅ Add reason field

    def __str__(self):
        return f"{self.student.username} applied for {self.job.title} ({self.status})"
