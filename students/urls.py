from django.urls import path
from . import views

urlpatterns = [
    path('home/', views.student_home, name='student_home'),
    path('about/', views.student_about, name='student_about'),
    path('', views.student_list, name='student_list'),
    path('add/', views.student_create, name='student_create'),
    path('<int:pk>/edit/', views.student_update, name='student_update'),
    path('<int:pk>/delete/', views.student_delete, name='student_delete'),
]
