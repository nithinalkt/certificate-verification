from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from .models import CustomUser, University, Certificate

class TestCertificateIssuance(TestCase):

    def setUp(self):
        self.university_user = CustomUser.objects.create_user(username='uni1', password='pass', role='university')
        self.university = University.objects.create(user=self.university_user, name='Test University', address='123 Main St')
        self.student_user = CustomUser.objects.create_user(username='student1', password='pass', role='student')

    def test_certificate_creation(self):
        cert = Certificate.objects.create(
            student=self.student_user,
            university=self.university,
            course_name='B.Tech',
            department='CSE',
            academic_year='2025',
            reg_no='12345',
            join_date='2021-08-01',
            end_date='2025-05-31',
            cgpa=9.1
        )
        self.assertIsNotNone(cert.certificate_hash)
        self.assertIsNotNone(cert.blockchain_hash)
        self.assertTrue(cert.qr_code)