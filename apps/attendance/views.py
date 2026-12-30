from datetime import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from apps.academics.models import Section
from apps.accounts.permissions import is_admin, is_teacher_or_admin
from apps.students.models import Student
from .models import Attendance

VALID_STATUSES = {'P', 'A', 'L'}


def _parse_date(date_str, default):
    if not date_str:
        return default, True
    try:
        return datetime.strptime(date_str, '%Y-%m-%d').date(), True
    except ValueError:
        return default, False


def _sections_for_user(user):
    if is_admin(user):
        return Section.objects.select_related('class_name').all()
    teacher = getattr(user, 'teacher_profile', None)
    if teacher and teacher.classes.exists():
        return Section.objects.select_related('class_name').filter(
            class_name__in=teacher.classes.all()
        )
    return Section.objects.select_related('class_name').all()


@login_required
def mark_attendance(request):
    """Allow teachers and admins to mark or update attendance for a section and date."""
    if not is_teacher_or_admin(request.user):
        messages.error(request, 'Only teachers or admins can mark attendance.')
        return redirect('dashboard')

    sections = _sections_for_user(request.user)
    selected_section = None
    today = timezone.now().date()
    selected_date, date_ok = _parse_date(
        request.POST.get('date') if request.method == 'POST' else request.GET.get('date'),
        today,
    )
    if not date_ok:
        messages.error(request, 'Invalid date format; showing today instead.')

    rows = []

    if request.method == 'POST':
        section_id = request.POST.get('section')
        selected_section = get_object_or_404(sections, id=section_id)
        students = Student.objects.filter(
            section=selected_section, is_active=True
        ).select_related('user')

        for student in students:
            status = request.POST.get(f'status_{student.id}', 'P')
            if status not in VALID_STATUSES:
                status = 'P'
            Attendance.objects.update_or_create(
                student=student,
                date=selected_date,
                defaults={
                    'section': selected_section,
                    'status': status,
                    'marked_by': request.user,
                },
            )
        messages.success(request, 'Attendance marked successfully.')
        return redirect(
            f"{request.path}?section={selected_section.id}&date={selected_date.isoformat()}"
        )

    section_param = request.GET.get('section')
    if section_param:
        selected_section = get_object_or_404(sections, id=section_param)
        students = Student.objects.filter(
            section=selected_section, is_active=True
        ).select_related('user')
        existing = {
            a.student_id: a.status
            for a in Attendance.objects.filter(student__in=students, date=selected_date)
        }
        rows = [
            {'student': student, 'status': existing.get(student.id, 'P')}
            for student in students
        ]

    return render(request, 'attendance/mark.html', {
        'sections': sections,
        'selected_section': selected_section,
        'rows': rows,
        'today': selected_date,
    })


@login_required
def attendance_report(request):
    """Show section attendance report for teachers and admins."""
    if not is_teacher_or_admin(request.user):
        messages.error(request, 'Only teachers or admins can view attendance reports.')
        return redirect('dashboard')

    sections = _sections_for_user(request.user)
    selected_section = None
    date, date_ok = _parse_date(request.GET.get('date'), timezone.now().date())
    if not date_ok:
        messages.error(request, 'Invalid date format; showing today instead.')
    attendances = []

    section_param = request.GET.get('section')
    if section_param:
        selected_section = get_object_or_404(sections, id=section_param)
        attendances = Attendance.objects.filter(
            section=selected_section,
            date=date,
        ).select_related('student__user')

    return render(request, 'attendance/report.html', {
        'sections': sections,
        'selected_section': selected_section,
        'date': date,
        'attendances': attendances,
    })
