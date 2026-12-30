from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, render

from apps.academics.models import AcademicYear, Class, Section, Subject
from apps.accounts.permissions import is_admin, is_teacher_or_admin, notices_for_user
from apps.attendance.models import Attendance
from apps.exams.models import Exam, Marks
from apps.fees.models import FeePayment
from apps.notices.models import Notice
from apps.students.models import Student
from apps.teachers.models import Teacher
from apps.timetable.models import Timetable


@login_required
def dashboard_home(request):
    """Render the school overview dashboard with class cards, teachers, and role actions."""
    effective_role = 'admin' if is_admin(request.user) else request.user.role
    current_year = AcademicYear.objects.filter(is_current=True).first() or AcademicYear.objects.order_by('-start_date').first()

    classes = (
        Class.objects.select_related('academic_year')
        .annotate(
            student_count=Count('student', distinct=True),
            section_count=Count('sections', distinct=True),
        )
        .order_by('id')
    )
    teachers = (
        Teacher.objects.select_related('user')
        .prefetch_related('subjects', 'classes')
        .filter(is_active=True)
        .order_by('user__first_name', 'user__username')
    )

    context = {
        'role': effective_role,
        'current_year': current_year,
        'total_students': Student.objects.filter(is_active=True).count(),
        'total_teachers': teachers.count(),
        'total_classes': classes.count(),
        'total_sections': Section.objects.count(),
        'total_subjects': Subject.objects.count(),
        'classes': classes,
        'teachers': teachers,
        'notices': notices_for_user(Notice.objects.filter(is_active=True), request.user)[:5],
        'upcoming_exams': Exam.objects.select_related('academic_year').order_by('-start_date')[:4],
    }

    if effective_role == 'admin':
        context['pending_fees'] = FeePayment.objects.filter(status='pending').count()
    elif effective_role == 'teacher':
        try:
            teacher = request.user.teacher_profile
            context['teacher'] = teacher
            context['subjects'] = teacher.subjects.all()
            context['teacher_classes'] = teacher.classes.all()
        except Teacher.DoesNotExist:
            context['teacher'] = None
    elif effective_role == 'accountant':
        context['pending_fees'] = FeePayment.objects.filter(status='pending').count()
        context['paid_fees'] = FeePayment.objects.filter(status='paid').count()
        context['total_collected'] = (
            FeePayment.objects.filter(status__in=['paid', 'partial']).aggregate(
                total=Sum('amount_paid')
            )['total']
            or 0
        )

    return render(request, 'dashboard/index.html', context)


@login_required
def class_students(request, pk):
    """Display all students, sections, subjects, and teachers for a particular class."""
    cls = get_object_or_404(Class.objects.select_related('academic_year'), pk=pk)
    sections = cls.sections.all().order_by('name')
    selected_section = None

    students = (
        Student.objects.filter(current_class=cls)
        .select_related('user', 'section')
        .order_by('section__name', 'roll_number', 'user__first_name', 'user__username')
    )

    section_id = request.GET.get('section')
    if section_id:
        selected_section = get_object_or_404(sections, pk=section_id)
        students = students.filter(section=selected_section)

    return render(request, 'dashboard/class_students.html', {
        'cls': cls,
        'sections': sections,
        'selected_section': selected_section,
        'students': students,
        'subjects': cls.subjects.all(),
        'teachers': cls.teachers.select_related('user').prefetch_related('subjects').filter(is_active=True),
    })


@login_required
def student_detail(request, pk):
    """Display detailed information for a student."""
    student = get_object_or_404(
        Student.objects.select_related('user', 'current_class__academic_year', 'section'),
        pk=pk,
    )
    can_view_sensitive = is_teacher_or_admin(request.user) or request.user == student.user

    total_days = Attendance.objects.filter(student=student).count()
    present_days = Attendance.objects.filter(student=student, status='P').count()
    absent_days = Attendance.objects.filter(student=student, status='A').count()
    leave_days = Attendance.objects.filter(student=student, status='L').count()
    attendance_percent = (present_days / total_days * 100) if total_days else 0

    payments = []
    marks = []
    if can_view_sensitive:
        payments = FeePayment.objects.filter(student=student).select_related('fee_structure').order_by('-payment_date')
        marks = Marks.objects.filter(
            student=student,
            exam_schedule__exam__is_published=True,
        ).select_related('exam_schedule__exam', 'exam_schedule__subject')

    return render(request, 'dashboard/student_detail.html', {
        'student': student,
        'can_view_sensitive': can_view_sensitive,
        'can_edit': is_admin(request.user),
        'total_days': total_days,
        'present_days': present_days,
        'absent_days': absent_days,
        'leave_days': leave_days,
        'attendance_percent': attendance_percent,
        'payments': payments,
        'marks': marks,
    })


@login_required
def teacher_detail(request, pk):
    """Display detailed information for a teacher (accessible to students and all users)."""
    teacher = get_object_or_404(Teacher.objects.select_related('user'), pk=pk)
    timetable_entries = (
        Timetable.objects.filter(teacher=teacher)
        .select_related('section__class_name', 'subject')
        .order_by('day', 'period_number')
    )
    return render(request, 'dashboard/teacher_detail.html', {
        'teacher': teacher,
        'subjects': teacher.subjects.all(),
        'classes': teacher.classes.select_related('academic_year').all(),
        'timetable_entries': timetable_entries,
        'can_edit': is_admin(request.user),
    })
