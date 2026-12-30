from django.contrib import admin
from .models import AcademicYear, Class, Section, Subject

# Register your models here.

admin.site.register(AcademicYear)
admin.site.register(Class)
admin.site.register(Section)
admin.site.register(Subject)
