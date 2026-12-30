from django.contrib import admin
from .models import Exam, ExamSchedule, Marks

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('name', 'academic_year', 'start_date', 'end_date', 'is_published')
    list_filter = ('academic_year', 'is_published')
    filter_horizontal = ('classes',)

@admin.register(ExamSchedule)
class ExamScheduleAdmin(admin.ModelAdmin):
    list_display = ('exam', 'subject', 'class_name', 'exam_date', 'max_marks')
    list_filter = ('exam', 'class_name')

@admin.register(Marks)
class MarksAdmin(admin.ModelAdmin):
    list_display = ('student', 'exam_schedule', 'marks_obtained', 'percentage')
    list_filter = ('exam_schedule__exam',)
    search_fields = ('student__user__username', 'student__admission_number')
    raw_id_fields = ('student', 'entered_by')
