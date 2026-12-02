from django.contrib import admin
from .models import Student

class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'name', 'age', 'course', 'year_level', 'email', 'address')

admin.site.register(Student, StudentAdmin)
