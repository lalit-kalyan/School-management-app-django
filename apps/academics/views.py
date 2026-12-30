from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import redirect, render

from apps.accounts.permissions import is_admin
from .forms import AcademicYearForm, ClassForm, SectionForm, SubjectForm
from .models import AcademicYear, Class, Section, Subject


@login_required
@user_passes_test(is_admin)
def academics_overview(request):
    """Display academic years, classes, sections, and subjects."""
    return render(request, 'academics/overview.html', {
        'years': AcademicYear.objects.all().order_by('-start_date'),
        'classes': Class.objects.select_related('academic_year').all(),
        'sections': Section.objects.select_related('class_name').all(),
        'subjects': Subject.objects.prefetch_related('classes').all(),
    })


def _handle_create_form(request, form_class, title, success_message):
    if request.method == 'POST':
        form = form_class(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, success_message)
            return redirect('academics_overview')
    else:
        form = form_class()
    return render(request, 'academics/form.html', {'form': form, 'title': title})


@login_required
@user_passes_test(is_admin)
def academic_year_add(request):
    """Create a new academic year."""
    return _handle_create_form(
        request, AcademicYearForm, 'Add Academic Year', 'Academic year added.'
    )


@login_required
@user_passes_test(is_admin)
def class_add(request):
    """Create a new class."""
    return _handle_create_form(request, ClassForm, 'Add Class', 'Class added.')


@login_required
@user_passes_test(is_admin)
def section_add(request):
    """Create a new section."""
    return _handle_create_form(request, SectionForm, 'Add Section', 'Section added.')


@login_required
@user_passes_test(is_admin)
def subject_add(request):
    """Create a new subject."""
    return _handle_create_form(request, SubjectForm, 'Add Subject', 'Subject added.')
