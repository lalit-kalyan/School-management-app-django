from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.academics.models import AcademicYear, Class, Section
from apps.attendance.models import Attendance
from apps.students.models import Student
from apps.teachers.models import Teacher

User = get_user_model()


class AttendanceWorkflowTests(TestCase):
    def setUp(self):
        self.teacher_user = User.objects.create_user(
            username='att_teacher', password='pw', role='teacher'
        )
        self.student_user = User.objects.create_user(
            username='att_student', password='pw', role='student'
        )
        self.year = AcademicYear.objects.create(
            name='2025-26',
            start_date=date(2025, 4, 1),
            end_date=date(2026, 3, 31),
        )
        self.cls = Class.objects.create(name='Class 8', academic_year=self.year)
        self.other_cls = Class.objects.create(name='Class 7', academic_year=self.year)
        self.sec = Section.objects.create(name='A', class_name=self.cls)
        self.other_sec = Section.objects.create(name='B', class_name=self.other_cls)
        self.teacher = Teacher.objects.create(
            user=self.teacher_user,
            employee_id='EMP800',
            joining_date=date(2022, 1, 1),
        )
        self.teacher.classes.add(self.cls)
        self.student = Student.objects.create(
            user=self.student_user,
            admission_number='ADM800',
            roll_number='2',
            current_class=self.cls,
            section=self.sec,
            date_of_birth=date(2012, 1, 1),
            gender='male',
        )

    def test_teacher_marks_attendance_and_cannot_access_unassigned_section(self):
        self.client.force_login(self.teacher_user)
        unassigned_resp = self.client.get(
            f"{reverse('mark_attendance')}?section={self.other_sec.id}"
        )
        self.assertEqual(unassigned_resp.status_code, 404)

        post_resp = self.client.post(
            reverse('mark_attendance'),
            {
                'section': self.sec.id,
                'date': '2025-10-01',
                f'status_{self.student.id}': 'A',
            },
        )
        self.assertEqual(post_resp.status_code, 302)
        att = Attendance.objects.get(student=self.student, date=date(2025, 10, 1))
        self.assertEqual(att.status, 'A')

        # Pre-selected as Absent when loaded again
        load_resp = self.client.get(
            f"{reverse('mark_attendance')}?section={self.sec.id}&date=2025-10-01"
        )
        self.assertContains(load_resp, 'value="A" checked')

    def test_student_cannot_view_attendance_report(self):
        self.client.force_login(self.student_user)
        resp = self.client.get(reverse('attendance_report'))
        self.assertRedirects(resp, reverse('dashboard'))
