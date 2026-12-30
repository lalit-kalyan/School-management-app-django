from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.academics.models import AcademicYear, Class, Section, Subject
from apps.exams.models import Exam, ExamSchedule, Marks
from apps.students.models import Student
from apps.teachers.models import Teacher

User = get_user_model()


class ExamWorkflowTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username='exam_admin', password='pw', role='admin'
        )
        self.teacher_user = User.objects.create_user(
            username='exam_teacher', password='pw', role='teacher'
        )
        self.student_user = User.objects.create_user(
            username='exam_student', password='pw', role='student'
        )
        self.year = AcademicYear.objects.create(
            name='2025-26',
            start_date=date(2025, 4, 1),
            end_date=date(2026, 3, 31),
        )
        self.cls = Class.objects.create(name='Class 9', academic_year=self.year)
        self.sec = Section.objects.create(name='A', class_name=self.cls)
        self.subj = Subject.objects.create(name='Science', code='SCI')
        self.subj.classes.add(self.cls)
        self.teacher = Teacher.objects.create(
            user=self.teacher_user,
            employee_id='EMP900',
            joining_date=date(2022, 1, 1),
        )
        self.teacher.classes.add(self.cls)
        self.student = Student.objects.create(
            user=self.student_user,
            admission_number='ADM900',
            roll_number='5',
            current_class=self.cls,
            section=self.sec,
            date_of_birth=date(2011, 1, 1),
            gender='female',
        )
        self.exam = Exam.objects.create(
            name='Midterm',
            academic_year=self.year,
            start_date=date(2025, 9, 1),
            end_date=date(2025, 9, 10),
            is_published=False,
        )
        self.exam.classes.add(self.cls)
        self.schedule = ExamSchedule.objects.create(
            exam=self.exam,
            subject=self.subj,
            class_name=self.cls,
            exam_date=date(2025, 9, 2),
            max_marks=100,
            pass_marks=33,
        )

    def test_enter_marks_and_publish_visibility(self):
        self.client.force_login(self.teacher_user)
        resp = self.client.post(
            reverse('enter_marks'),
            {
                'exam': self.exam.id,
                'section': self.sec.id,
                f'marks_{self.student.id}_{self.schedule.id}': '88.5',
            },
        )
        self.assertEqual(resp.status_code, 302)
        mark = Marks.objects.get(student=self.student, exam_schedule=self.schedule)
        self.assertEqual(float(mark.marks_obtained), 88.5)

        # Pre-filled on reload
        load_resp = self.client.get(
            f"{reverse('enter_marks')}?exam={self.exam.id}&section={self.sec.id}"
        )
        self.assertContains(load_resp, 'value="88.50"')

        # Hidden from student while unpublished
        self.client.force_login(self.student_user)
        unpub_resp = self.client.get(reverse('view_result'))
        self.assertNotContains(unpub_resp, 'Midterm')

        # Admin publishes exam
        self.client.force_login(self.admin)
        self.client.post(reverse('exam_toggle_publish', args=[self.exam.id]))

        self.client.force_login(self.student_user)
        pub_resp = self.client.get(reverse('view_result'))
        self.assertContains(pub_resp, 'Midterm')
        self.assertContains(pub_resp, '88.50')
