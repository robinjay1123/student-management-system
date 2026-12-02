from django import forms
from .models import Student

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['student_id', 'name', 'age', 'course', 'year_level', 'email', 'address']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['student_id'].required = False
        if not self.instance.pk:
            next_id = Student.generate_next_student_id()
            self.fields['student_id'].initial = next_id
            self.fields['student_id'].widget.attrs['placeholder'] = f"Auto-generated: {next_id}"
            self.fields['student_id'].help_text = f"Leave blank to auto-generate ID ({next_id})."

    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name and len(name) < 2:
            raise forms.ValidationError("Name must be at least 2 characters.")
        return name

    def clean_year_level(self):
        year_level = self.cleaned_data.get('year_level')
        if year_level is not None and (year_level < 1 or year_level > 4):
            raise forms.ValidationError("Year level must be between 1 and 4.")
        return year_level

    def clean_student_id(self):
        student_id = self.cleaned_data.get('student_id')
        if not student_id:
            if not self.instance.pk:
                return Student.generate_next_student_id()
            return self.instance.student_id
        return student_id
