from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Teacher
from .forms import TeacherForm

def teacher_home(request):
    total_teachers = Teacher.objects.count()
    total_departments = Teacher.objects.values('department').distinct().count()
    return render(request, 'teachers/home.html', {
        'total_teachers': total_teachers,
        'total_departments': total_departments,
    })

def teacher_about(request):
    return render(request, 'teachers/about.html')

def teacher_list(request):
    teachers = Teacher.objects.all().order_by('id')

    # Filtering by department
    department = request.GET.get('department')
    if department:
        teachers = teachers.filter(department=department)

    departments = Teacher.objects.values_list('department', flat=True).distinct()

    # Pagination (10 per page)
    paginator = Paginator(teachers, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'teachers/teacher_list.html', {
        'teachers': page_obj,
        'page_obj': page_obj,
        'departments': departments,
        'selected_department': department,
    })

def teacher_create(request):
    if request.method == 'POST':
        form = TeacherForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher added successfully!')
            return redirect('teacher_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = TeacherForm()

    return render(request, 'teachers/teacher_form.html', {
        'form': form,
        'title': 'Add Teacher',
    })

def teacher_update(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        form = TeacherForm(request.POST, instance=teacher)
        if form.is_valid():
            form.save()
            messages.success(request, 'Teacher updated successfully!')
            return redirect('teacher_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = TeacherForm(instance=teacher)

    return render(request, 'teachers/teacher_form.html', {
        'form': form,
        'teacher': teacher,
        'title': 'Edit Teacher',
    })

def teacher_delete(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        teacher.delete()
        messages.success(request, 'Teacher deleted successfully!')
        return redirect('teacher_list')

    return render(request, 'teachers/teacher_confirm_delete.html', {
        'teacher': teacher,
    })
