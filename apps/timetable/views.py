from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.academics.models import Section
from apps.accounts.permissions import is_admin
from .forms import TimetableForm
from .models import Timetable


@login_required
def timetable_view(request):
    """Display timetable entries for a selected section."""
    sections = Section.objects.select_related('class_name').all()
    selected_section = None
    timetable = []

    section_id = request.GET.get('section')
    if section_id:
        selected_section = get_object_or_404(Section, id=section_id)
        timetable = list(
            Timetable.objects.filter(section=selected_section)
            .select_related('subject', 'teacher__user')
            .order_by('day', 'period_number')
        )

    days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday']
    timetable_by_day = {
        day: [t for t in timetable if t.day == day]
        for day in days
    }

    return render(request, 'timetable/view.html', {
        'sections': sections,
        'selected_section': selected_section,
        'timetable_by_day': timetable_by_day,
        'timetable': timetable,
        'can_manage': is_admin(request.user),
    })


@login_required
@user_passes_test(is_admin)
def timetable_add(request):
    """Add a timetable entry for a section."""
    if request.method == 'POST':
        form = TimetableForm(request.POST)
        if form.is_valid():
            entry = form.save()
            messages.success(request, 'Timetable entry added.')
            return redirect(f"/timetable/?section={entry.section_id}")
    else:
        initial = {}
        if request.GET.get('section'):
            initial['section'] = request.GET.get('section')
        form = TimetableForm(initial=initial)
    return render(request, 'timetable/form.html', {'form': form, 'title': 'Add Timetable Entry'})


@login_required
@user_passes_test(is_admin)
@require_POST
def timetable_delete(request, pk):
    """Delete a timetable entry."""
    entry = get_object_or_404(Timetable, pk=pk)
    section_id = entry.section_id
    entry.delete()
    messages.success(request, 'Timetable entry removed.')
    return redirect(f"/timetable/?section={section_id}")
