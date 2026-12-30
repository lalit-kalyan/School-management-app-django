from django.contrib import admin
from .models import Timetable

@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = ('section', 'day', 'period_number', 'start_time', 'end_time', 'subject', 'teacher')
    list_filter = ('section', 'day')
    ordering = ('section', 'day', 'period_number')
