from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Student
from .forms import StudentForm

def student_home(request):
    total_students = Student.objects.count()
    total_courses = Student.objects.values('course').distinct().count()
    return render(request, 'students/home.html', {
        'total_students': total_students,
        'total_courses': total_courses,
    })

def student_about(request):
    return render(request, 'students/about.html')

def student_list(request):
    students = Student.objects.all().order_by('id')

    # Filtering by course
    course = request.GET.get('course')
    if course:
        students = students.filter(course=course)

    courses = Student.objects.values_list('course', flat=True).distinct()

    # Pagination (10 per page)
    paginator = Paginator(students, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'students/students_list.html', {
        'students': page_obj,
        'page_obj': page_obj,
        'courses': courses,
        'selected_course': course,
    })

def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student added successfully!')
            return redirect('student_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm()

    return render(request, 'students/student_form.html', {
        'form': form,
        'title': 'Add Student',
    })

def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully!')
            return redirect('student_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm(instance=student)

    return render(request, 'students/student_form.html', {
        'form': form,
        'student': student,
        'title': 'Edit Student',
    })

def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted successfully!')
        return redirect('student_list')

    return render(request, 'students/student_confirm_delete.html', {
        'student': student,
    })
