import re
from django.db import models

class Student(models.Model):
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    course = models.CharField(max_length=100)
    email = models.EmailField(unique=True, default='student@example.com')
    address = models.CharField(max_length=255, default='San Carlos City')
    year_level = models.IntegerField(default=1)
    student_id = models.CharField(max_length=20, unique=True, default='26-SC-0000')

    @classmethod
    def generate_next_student_id(cls):
        highest_num = 0
        for s_id in cls.objects.values_list('student_id', flat=True):
            match = re.search(r'(\d+)$', str(s_id))
            if match:
                num = int(match.group(1))
                if num > highest_num:
                    highest_num = num
        return f"26-SC-{highest_num + 1:04d}"

    def __str__(self):
        return f"{self.student_id} - {self.name}"
