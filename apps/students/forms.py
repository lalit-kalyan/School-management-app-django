from django import forms
from .models import Student
from apps.academics.models import Class, Section

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['user', 'admission_number', 'roll_number','date_of_birth', 'current_class', 'section', 
                    'gender', 'address', 'is_active']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500'
            })