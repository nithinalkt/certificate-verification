from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView
from .views import verify_certificate
from .views import *
from .models import Certificate
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard_redirect, name='dashboard_redirect'),
    path('university/', views.university_dashboard, name='university_dashboard'),
    path('student/', views.student_dashboard, name='student_dashboard'),
    path('company/', views.company_dashboard, name='company_dashboard'),
    path('placement/', views.placement_dashboard, name='placement_dashboard'),
    path('issue-certificate/', views.issue_certificate, name='issue_certificate'),
    path("verify/", verify_certificate, name="verify_certificate"),
    path('verify/', verify_certificate_page, name='verify_certificate_page'),
    path("verify/<str:certificate_hash>/", verify_certificate, name="verify_certificate"),
    path("certificate/pdf/<str:certificate_hash>/", generate_certificate_pdf, name="generate_certificate_pdf"),
    path('view-certificates/', view_certificates, name='view_certificates'),
    path("post-job/", post_job, name="post_job"),
    path("view-job-applications/", view_job_applications, name="view_job_applications"),
    path("apply-for-job/<int:job_id>/", apply_for_job, name="apply_for_job"),
    path('view-certificates/<int:student_id>/', views.view_certificates, name='view_certificates'),
    path("update-application-status/<int:application_id>/", update_application_status, name="update_application_status"),  # ✅ ADD THIS











]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)