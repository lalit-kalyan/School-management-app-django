from django.contrib import admin
from .models import Student

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('user', 'admission_number', 'roll_number', 'current_class', 'section', 'is_active')
    list_filter = ('current_class', 'section', 'is_active', 'gender')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'admission_number')
    raw_id_fields = ('user',)
