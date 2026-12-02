from django.db import models

class Teacher(models.Model):
    teacher_id = models.CharField(max_length=20, unique=True, default='23-TC-0000')
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    subject = models.CharField(max_length=100)
    email = models.EmailField(unique=True, default='teacher@example.com')
    phone = models.CharField(max_length=20, blank=True, default='')
    address = models.CharField(max_length=255, default='San Carlos City')

    def __str__(self):
        return f"{self.teacher_id} - {self.name}"
