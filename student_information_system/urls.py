"""
URL configuration for student_information_system project.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.generic.base import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/students/home/', permanent=False), name='home_redirect'),
    path('students/', include('students.urls')),
    path('teachers/', include('teachers.urls')),
]
