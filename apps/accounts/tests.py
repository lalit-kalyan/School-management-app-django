from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.academics.models import AcademicYear, Class, Section, Subject
from apps.fees.models import FeePayment, FeeStructure
from apps.notices.models import Notice
from apps.students.models import Student
from apps.teachers.models import Teacher

User = get_user_model()


class AccountsAndRoutingTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='admin1', password='pw', role='admin'
        )
        self.superuser = User.objects.create_superuser(
            username='super1', email='s@example.com', password='pw'
        )
        self.student_user = User.objects.create_user(
            username='stud1', password='pw', role='student'
        )
        self.accountant = User.objects.create_user(
            username='acc1', password='pw', role='accountant'
        )
        self.parent = User.objects.create_user(
            username='par1', password='pw', role='parent'
        )
        self.year = AcademicYear.objects.create(
            name='2025-26',
            start_date=date(2025, 4, 1),
            end_date=date(2026, 3, 31),
            is_current=True,
        )
        self.cls = Class.objects.create(name='Class 10', academic_year=self.year)
        self.sec = Section.objects.create(name='A', class_name=self.cls)
        self.student = Student.objects.create(
            user=self.student_user,
            admission_number='ADM001',
            roll_number='1',
            current_class=self.cls,
            section=self.sec,
            date_of_birth=date(2010, 5, 1),
            gender='male',
        )

    def test_root_redirects_to_dashboard_then_login(self):
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp.url, reverse('dashboard'))

        resp2 = self.client.get('/', follow=True)
        self.assertEqual(resp2.status_code, 200)
        self.assertIn(reverse('login'), resp2.redirect_chain[-1][0])

    def test_register_disallows_privileged_roles(self):
        resp = self.client.post(
            reverse('register'),
            {
                'username': 'hacker',
                'email': 'h@example.com',
                'phone': '123',
                'role': 'teacher',
                'password1': 'StrongPass123!',
                'password2': 'StrongPass123!',
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(username='hacker').exists())

    def test_register_student_creates_profile(self):
        resp = self.client.post(
            reverse('register'),
            {
                'username': 'newstud',
                'email': 'ns@example.com',
                'phone': '123',
                'role': 'student',
                'password1': 'StrongPass123!',
                'password2': 'StrongPass123!',
            },
        )
        self.assertRedirects(resp, reverse('login'))
        user = User.objects.get(username='newstud')
        self.assertTrue(Student.objects.filter(user=user).exists())

    def test_logout_requires_post(self):
        self.client.force_login(self.student_user)
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        resp = self.client.post(reverse('logout'))
        self.assertRedirects(resp, reverse('login'))

    def test_superuser_can_access_admin_views_and_dashboard(self):
        self.client.force_login(self.superuser)
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 200)
        self.assertEqual(self.client.get(reverse('student_list')).status_code, 200)
        self.assertEqual(self.client.get(reverse('academics_overview')).status_code, 200)

    def test_accountant_dashboard_and_fee_access(self):
        structure = FeeStructure.objects.create(
            class_name=self.cls, academic_year=self.year, amount=5000
        )
        payment = FeePayment.objects.create(
            student=self.student,
            fee_structure=structure,
            amount_paid=5000,
            payment_date=date(2025, 6, 1),
            receipt_number='REC001',
            status='paid',
        )
        self.client.force_login(self.accountant)
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 200)
        self.assertEqual(self.client.get(reverse('fee_payment_list')).status_code, 200)
        pdf_resp = self.client.get(reverse('fee_receipt', args=[payment.pk]))
        self.assertEqual(pdf_resp.status_code, 200)
        self.assertEqual(pdf_resp['Content-Type'], 'application/pdf')

        self.client.force_login(self.student_user)
        self.assertEqual(self.client.get(reverse('fee_payment_list')).status_code, 302)

    def test_notices_filtered_by_target_role(self):
        all_notice = Notice.objects.create(
            title='General', content='All', target='all', is_active=True
        )
        teacher_notice = Notice.objects.create(
            title='Staff Only', content='Teachers', target='teachers', is_active=True
        )
        self.client.force_login(self.student_user)
        list_resp = self.client.get(reverse('notice_list'))
        self.assertEqual(list_resp.status_code, 200)
        self.assertContains(list_resp, 'General')
        self.assertNotContains(list_resp, 'Staff Only')
        self.assertEqual(
            self.client.get(reverse('notice_detail', args=[all_notice.pk])).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse('notice_detail', args=[teacher_notice.pk])).status_code,
            404,
        )

    def test_academics_and_timetable_flows(self):
        self.client.force_login(self.admin)
        subj = Subject.objects.create(name='Math', code='M101')
        subj.classes.add(self.cls)
        resp = self.client.post(
            reverse('timetable_add'),
            {
                'section': self.sec.id,
                'day': 'monday',
                'period_number': 1,
                'start_time': '09:00',
                'end_time': '09:45',
                'subject': subj.id,
            },
        )
        self.assertEqual(resp.status_code, 302)
        view_resp = self.client.get(f"{reverse('timetable')}?section={self.sec.id}")
        self.assertContains(view_resp, 'Math')
        self.assertEqual(
            self.client.get(f"{reverse('timetable')}?section=99999").status_code, 404
        )
