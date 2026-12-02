from django.contrib import admin
from .models import Teacher

class TeacherAdmin(admin.ModelAdmin):
    list_display = ('teacher_id', 'name', 'department', 'subject', 'email', 'phone', 'address')

admin.site.register(Teacher, TeacherAdmin)
