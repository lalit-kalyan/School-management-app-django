from django.db import models

# Create your models here.
class AcademicYear(models.Model):
    name = models.CharField(max_length=20)  # e.g. 2025-26
    start_date = models.DateField()
    end_date = models.DateField()
    is_current = models.BooleanField(default=False)

    def __str__(self):
        return self.name
    
class Class(models.Model):
    name = models.CharField(max_length=20)  # Class 1, Class 2, Class 10
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = "Classes"

    def __str__(self):
        return self.name    
    
    
class Section(models.Model):
    name = models.CharField(max_length=5)  # A, B, C
    class_name = models.ForeignKey(Class, on_delete=models.CASCADE, related_name='sections')

    def __str__(self):
        return f"{self.class_name} - {self.name}"    

class Subject(models.Model):
    name = models.CharField(max_length=50)
    code = models.CharField(max_length=10, blank=True, null=True)
    classes = models.ManyToManyField(Class, related_name='subjects')

    def __str__(self):
        return self.name    
