from django.contrib import admin
from .models import Attendance

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'section', 'date', 'status', 'marked_by')
    list_filter = ('date', 'status', 'section')
    search_fields = ('student__user__username', 'student__admission_number')
    date_hierarchy = 'date'
    raw_id_fields = ('student', 'marked_by')
