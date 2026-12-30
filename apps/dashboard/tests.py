from datetime import date, time
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.academics.models import AcademicYear, Class, Section, Subject
from apps.fees.models import FeePayment, FeeStructure
from apps.students.models import Student
from apps.teachers.models import Teacher
from apps.timetable.models import Timetable

User = get_user_model()


class DashboardDirectoryTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='dash_admin', password='pw', role='admin'
        )
        self.student_user = User.objects.create_user(
            username='dash_stud1',
            first_name='Aarav',
            last_name='Sharma',
            password='pw',
            role='student',
        )
        self.other_student_user = User.objects.create_user(
            username='dash_stud2',
            first_name='Meera',
            last_name='Patel',
            password='pw',
            role='student',
        )
        self.teacher_user = User.objects.create_user(
            username='dash_teacher',
            first_name='Ritu',
            last_name='Verma',
            email='ritu@school.test',
            password='pw',
            role='teacher',
        )
        self.year = AcademicYear.objects.create(
            name='2025-26',
            start_date=date(2025, 4, 1),
            end_date=date(2026, 3, 31),
            is_current=True,
        )
        self.cls = Class.objects.create(name='Class 10', academic_year=self.year)
        self.sec_a = Section.objects.create(name='A', class_name=self.cls)
        self.sec_b = Section.objects.create(name='B', class_name=self.cls)
        self.subj = Subject.objects.create(name='Physics', code='PHY10')
        self.subj.classes.add(self.cls)

        self.teacher = Teacher.objects.create(
            user=self.teacher_user,
            employee_id='EMP700',
            qualification='M.Sc. Physics',
            joining_date=date(2021, 6, 1),
        )
        self.teacher.subjects.add(self.subj)
        self.teacher.classes.add(self.cls)

        self.student1 = Student.objects.create(
            user=self.student_user,
            admission_number='ADM701',
            roll_number='1',
            current_class=self.cls,
            section=self.sec_a,
            date_of_birth=date(2010, 1, 15),
            gender='male',
            address='123 Main St',
        )
        self.student2 = Student.objects.create(
            user=self.other_student_user,
            admission_number='ADM702',
            roll_number='2',
            current_class=self.cls,
            section=self.sec_b,
            date_of_birth=date(2010, 2, 20),
            gender='female',
        )
        Timetable.objects.create(
            section=self.sec_a,
            day='monday',
            period_number=1,
            start_time=time(9, 0),
            end_time=time(9, 45),
            subject=self.subj,
            teacher=self.teacher,
        )
        structure = FeeStructure.objects.create(
            class_name=self.cls, academic_year=self.year, amount=2500
        )
        FeePayment.objects.create(
            student=self.student2,
            fee_structure=structure,
            amount_paid=2500,
            payment_date=date(2025, 7, 1),
            receipt_number='REC702',
            status='paid',
        )

    def test_student_sees_school_info_class_cards_and_teachers(self):
        self.client.force_login(self.student_user)
        resp = self.client.get(reverse('dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Class 10')
        self.assertContains(resp, 'Ritu Verma')
        self.assertContains(resp, 'M.Sc. Physics')
        self.assertContains(resp, 'Physics')
        self.assertContains(resp, reverse('dashboard_class_students', args=[self.cls.pk]))
        self.assertContains(resp, reverse('dashboard_teacher_detail', args=[self.teacher.pk]))

    def test_class_card_lists_students_and_filters_by_section(self):
        self.client.force_login(self.student_user)
        resp = self.client.get(reverse('dashboard_class_students', args=[self.cls.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Aarav Sharma')
        self.assertContains(resp, 'Meera Patel')
        self.assertContains(resp, reverse('dashboard_student_detail', args=[self.student1.pk]))

        filtered = self.client.get(
            f"{reverse('dashboard_class_students', args=[self.cls.pk])}?section={self.sec_a.pk}"
        )
        self.assertContains(filtered, 'Aarav Sharma')
        self.assertNotContains(filtered, 'Meera Patel')

    def test_student_detail_and_privacy(self):
        self.client.force_login(self.student_user)
        # Own detail shows sensitive fee/contact data
        own_resp = self.client.get(reverse('dashboard_student_detail', args=[self.student1.pk]))
        self.assertEqual(own_resp.status_code, 200)
        self.assertContains(own_resp, 'ADM701')
        self.assertContains(own_resp, '123 Main St')

        # Other student's detail shows profile info without fee receipt
        other_resp = self.client.get(reverse('dashboard_student_detail', args=[self.student2.pk]))
        self.assertEqual(other_resp.status_code, 200)
        self.assertContains(other_resp, 'ADM702')
        self.assertNotContains(other_resp, 'REC702')

        # Admin sees everything
        self.client.force_login(self.admin)
        admin_resp = self.client.get(reverse('dashboard_student_detail', args=[self.student2.pk]))
        self.assertContains(admin_resp, 'REC702')

    def test_teacher_detail_visible_to_students(self):
        self.client.force_login(self.student_user)
        resp = self.client.get(reverse('dashboard_teacher_detail', args=[self.teacher.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Ritu Verma')
        self.assertContains(resp, 'EMP700')
        self.assertContains(resp, 'M.Sc. Physics')
        self.assertContains(resp, 'Physics')
        self.assertContains(resp, 'Class 10')

    def test_legacy_accounts_dashboard_redirects(self):
        self.client.force_login(self.student_user)
        resp = self.client.get('/accounts/dashboard/')
        self.assertRedirects(resp, reverse('dashboard'))
