from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.permissions import is_admin, is_teacher_or_admin
from apps.academics.models import Section
from apps.exams.models import Exam, ExamSchedule, Marks
from apps.students.models import Student
from .forms import ExamForm, ExamScheduleForm


@login_required
@user_passes_test(is_admin)
def exam_list(request):
    """List exams and their schedules for admins."""
    exams = Exam.objects.select_related('academic_year').prefetch_related(
        'schedules__subject', 'schedules__class_name'
    ).order_by('-start_date')
    return render(request, 'exams/exam_list.html', {'exams': exams})


@login_required
@user_passes_test(is_admin)
def exam_add(request):
    """Create a new exam."""
    if request.method == 'POST':
        form = ExamForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Exam created successfully.')
            return redirect('exam_list')
    else:
        form = ExamForm()
    return render(request, 'exams/exam_form.html', {'form': form, 'title': 'Add Exam'})


@login_required
@user_passes_test(is_admin)
def exam_schedule_add(request, exam_id):
    """Add a subject schedule to an exam."""
    exam = get_object_or_404(Exam, id=exam_id)
    if request.method == 'POST':
        form = ExamScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save(commit=False)
            schedule.exam = exam
            schedule.save()
            messages.success(request, 'Exam schedule added.')
            return redirect('exam_list')
    else:
        form = ExamScheduleForm()
    return render(request, 'exams/exam_form.html', {
        'form': form,
        'title': f'Add Schedule - {exam.name}',
    })


@login_required
@user_passes_test(is_admin)
@require_POST
def exam_toggle_publish(request, exam_id):
    """Publish or unpublish an exam."""
    exam = get_object_or_404(Exam, id=exam_id)
    exam.is_published = not exam.is_published
    exam.save(update_fields=['is_published'])
    status_label = 'published' if exam.is_published else 'unpublished'
    messages.success(request, f'{exam.name} {status_label}.')
    return redirect('exam_list')


def _sections_for_marks_user(user):
    if is_admin(user):
        return Section.objects.select_related('class_name').all()
    teacher = getattr(user, 'teacher_profile', None)
    if teacher and teacher.classes.exists():
        return Section.objects.select_related('class_name').filter(
            class_name__in=teacher.classes.all()
        )
    return Section.objects.select_related('class_name').all()


@login_required
def enter_marks(request):
    """Allow teachers and admins to enter or update exam marks."""
    if not is_teacher_or_admin(request.user):
        messages.error(request, 'Only teachers or admins can enter marks.')
        return redirect('dashboard')

    exams = Exam.objects.filter(is_published=False)
    sections = _sections_for_marks_user(request.user)
    selected_exam = None
    selected_section = None
    students = []
    schedules = []
    rows = []

    if request.method == 'POST':
        exam_id = request.POST.get('exam')
        section_id = request.POST.get('section')
        selected_exam = get_object_or_404(Exam, id=exam_id)
        selected_section = get_object_or_404(sections, id=section_id)
        students = Student.objects.filter(
            section=selected_section, is_active=True
        ).select_related('user')
        schedules = ExamSchedule.objects.filter(
            exam=selected_exam, class_name=selected_section.class_name
        ).select_related('subject')

        invalid_entries = 0
        for student in students:
            for schedule in schedules:
                raw_val = request.POST.get(f'marks_{student.id}_{schedule.id}', '').strip()
                if not raw_val:
                    continue
                try:
                    marks_val = Decimal(raw_val)
                except InvalidOperation:
                    invalid_entries += 1
                    continue
                if marks_val < 0 or marks_val > schedule.max_marks:
                    invalid_entries += 1
                    continue
                Marks.objects.update_or_create(
                    student=student,
                    exam_schedule=schedule,
                    defaults={
                        'marks_obtained': marks_val,
                        'entered_by': request.user,
                    },
                )
        if invalid_entries:
            messages.warning(
                request,
                f'Saved valid marks; skipped {invalid_entries} out-of-range or invalid entry(s).',
            )
        else:
            messages.success(request, 'Marks saved successfully.')
        return redirect(f"{request.path}?exam={selected_exam.id}&section={selected_section.id}")

    exam_param = request.GET.get('exam')
    section_param = request.GET.get('section')
    if exam_param and section_param:
        selected_exam = get_object_or_404(Exam, id=exam_param)
        selected_section = get_object_or_404(sections, id=section_param)
        students = Student.objects.filter(
            section=selected_section, is_active=True
        ).select_related('user')
        schedules = list(
            ExamSchedule.objects.filter(
                exam=selected_exam, class_name=selected_section.class_name
            ).select_related('subject')
        )
        existing_marks = {
            (m.student_id, m.exam_schedule_id): m.marks_obtained
            for m in Marks.objects.filter(
                student__in=students, exam_schedule__in=schedules
            )
        }
        rows = [
            {
                'student': student,
                'cells': [
                    {
                        'schedule': schedule,
                        'value': existing_marks.get((student.id, schedule.id), ''),
                    }
                    for schedule in schedules
                ],
            }
            for student in students
        ]

    return render(request, 'exams/enter_marks.html', {
        'exams': exams,
        'sections': sections,
        'selected_exam': selected_exam,
        'selected_section': selected_section,
        'students': students,
        'schedules': schedules,
        'rows': rows,
    })


@login_required
def view_result(request):
    """Allow students to view published exam results."""
    if request.user.role != 'student':
        messages.error(request, 'Only students can view results.')
        return redirect('dashboard')

    try:
        student = request.user.student_profile
    except Student.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('dashboard')

    marks = Marks.objects.filter(
        student=student,
        exam_schedule__exam__is_published=True,
    ).select_related('exam_schedule__exam', 'exam_schedule__subject')

    results = {}
    for m in marks:
        exam_name = m.exam_schedule.exam.name
        results.setdefault(exam_name, []).append(m)

    return render(request, 'exams/result.html', {
        'student': student,
        'results': results,
    })
