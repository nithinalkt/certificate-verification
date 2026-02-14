from django.contrib import admin
from .models import CustomUser, University, Student, Company, PlacementCell, BlockchainBlock, Certificate, Job, JobApplication

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'email', 'role', 'is_staff', 'is_active')

@admin.register(University)
class UniversityAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'name', 'address')

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'university', 'name', 'email')

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'name')

@admin.register(PlacementCell)
class PlacementCellAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'university')

@admin.register(BlockchainBlock)
class BlockchainBlockAdmin(admin.ModelAdmin):
    list_display = ('id', 'index', 'timestamp', 'certificate_hash', 'previous_hash', 'block_hash')

@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'university', 'course_name', 'department', 'academic_year', 'reg_no', 'join_date', 'end_date', 'cgpa', 'issue_date', 'certificate_hash', 'blockchain_hash')

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('id', 'placement_cell', 'title', 'description', 'company', 'posted_on')

@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ('id', 'job', 'student', 'applied_on', 'status')
