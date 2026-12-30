from django import forms
from .models import Timetable

INPUT_CLASS = (
    'w-full px-3 py-2 border border-gray-300 rounded-lg '
    'focus:outline-none focus:ring-2 focus:ring-blue-500'
)


class TimetableForm(forms.ModelForm):
    class Meta:
        model = Timetable
        fields = ['section', 'day', 'period_number', 'start_time', 'end_time', 'subject', 'teacher']
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': INPUT_CLASS})
