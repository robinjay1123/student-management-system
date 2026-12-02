from django.test import TestCase, Client
from django.urls import reverse
from .models import Teacher

class TeacherModelAndCRUDTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.valid_teacher_data = {
            'teacher_id': '23-TC-0001',
            'name': 'Prof. Maria Santos',
            'department': 'College of Information Technology',
            'subject': 'Web Development',
            'email': 'maria.santos@school.edu',
            'phone': '+63 912 345 6789',
            'address': 'San Carlos City, Pangasinan',
        }

    def test_teacher_list_empty(self):
        response = self.client.get(reverse('teacher_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No Teacher Records Found")

    def test_teacher_create_success(self):
        response = self.client.post(reverse('teacher_create'), data=self.valid_teacher_data)
        self.assertRedirects(response, reverse('teacher_list'))
        self.assertTrue(Teacher.objects.filter(teacher_id='23-TC-0001').exists())
        teacher = Teacher.objects.get(teacher_id='23-TC-0001')
        self.assertEqual(teacher.name, 'Prof. Maria Santos')
        self.assertEqual(teacher.department, 'College of Information Technology')
        self.assertEqual(teacher.subject, 'Web Development')
        self.assertEqual(teacher.phone, '+63 912 345 6789')
        self.assertEqual(teacher.address, 'San Carlos City, Pangasinan')

    def test_teacher_list_displays_all_fields(self):
        teacher = Teacher.objects.create(**self.valid_teacher_data)
        response = self.client.get(reverse('teacher_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, teacher.teacher_id)
        self.assertContains(response, teacher.name)
        self.assertContains(response, teacher.department)
        self.assertContains(response, teacher.subject)
        self.assertContains(response, teacher.email)
        self.assertContains(response, teacher.phone)

    def test_teacher_update_success(self):
        teacher = Teacher.objects.create(**self.valid_teacher_data)
        updated_data = self.valid_teacher_data.copy()
        updated_data['name'] = 'Dr. Maria Santos-Cruz'
        updated_data['department'] = 'College of Computer Studies'
        updated_data['subject'] = 'Advanced Cloud Computing'

        response = self.client.post(reverse('teacher_update', kwargs={'pk': teacher.pk}), data=updated_data)
        self.assertRedirects(response, reverse('teacher_list'))
        teacher.refresh_from_db()
        self.assertEqual(teacher.name, 'Dr. Maria Santos-Cruz')
        self.assertEqual(teacher.department, 'College of Computer Studies')
        self.assertEqual(teacher.subject, 'Advanced Cloud Computing')

    def test_teacher_delete_confirm_and_delete(self):
        teacher = Teacher.objects.create(**self.valid_teacher_data)
        # GET confirm delete page
        response = self.client.get(reverse('teacher_delete', kwargs={'pk': teacher.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Are you sure you want to permanently delete")
        self.assertContains(response, teacher.name)
        self.assertContains(response, teacher.teacher_id)

        # POST delete
        delete_response = self.client.post(reverse('teacher_delete', kwargs={'pk': teacher.pk}))
        self.assertRedirects(delete_response, reverse('teacher_list'))
        self.assertFalse(Teacher.objects.filter(pk=teacher.pk).exists())

    def test_empty_required_fields_fails(self):
        response = self.client.post(reverse('teacher_create'), data={
            'teacher_id': '',
            'name': '',
            'department': '',
            'subject': '',
            'email': '',
            'phone': '',
            'address': '',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'name', 'This field is required.')
        self.assertFormError(response.context['form'], 'teacher_id', 'This field is required.')
        self.assertFormError(response.context['form'], 'department', 'This field is required.')
        self.assertFormError(response.context['form'], 'subject', 'This field is required.')
        self.assertFormError(response.context['form'], 'email', 'This field is required.')
        self.assertFormError(response.context['form'], 'address', 'This field is required.')

    def test_invalid_email_fails(self):
        data = self.valid_teacher_data.copy()
        data['email'] = 'not-a-valid-email'
        response = self.client.post(reverse('teacher_create'), data=data)
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'email', 'Enter a valid email address.')

    def test_duplicate_teacher_id_fails(self):
        Teacher.objects.create(**self.valid_teacher_data)
        second_data = self.valid_teacher_data.copy()
        second_data['email'] = 'other.teacher@school.edu'
        response = self.client.post(reverse('teacher_create'), data=second_data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue('teacher_id' in response.context['form'].errors)

    def test_duplicate_email_fails(self):
        Teacher.objects.create(**self.valid_teacher_data)
        second_data = self.valid_teacher_data.copy()
        second_data['teacher_id'] = '23-TC-9999'
        response = self.client.post(reverse('teacher_create'), data=second_data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue('email' in response.context['form'].errors)

    def test_name_min_length(self):
        data = self.valid_teacher_data.copy()
        data['name'] = 'M'
        response = self.client.post(reverse('teacher_create'), data=data)
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'name', 'Name must be at least 2 characters.')

    def test_department_filtering(self):
        Teacher.objects.create(teacher_id='T-IT', name='Prof. IT', department='IT Dept', subject='Networks', email='it@school.edu', address='City')
        Teacher.objects.create(teacher_id='T-ENG', name='Prof. Eng', department='Engineering', subject='Calculus', email='eng@school.edu', address='City')

        response = self.client.get(reverse('teacher_list') + '?department=IT Dept')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Prof. IT')
        self.assertNotContains(response, 'Prof. Eng')

    def test_teacher_pagination_ten_records_per_page(self):
        for i in range(14):
            Teacher.objects.create(
                teacher_id=f'23-TPAGE-{i:04d}',
                name=f'Teacher {i}',
                department='IT Dept',
                subject=f'Subject {i}',
                email=f'teacher{i}@school.edu',
                address='San Carlos'
            )

        response_p1 = self.client.get(reverse('teacher_list') + '?page=1')
        self.assertEqual(response_p1.status_code, 200)
        self.assertEqual(len(response_p1.context['teachers']), 10)

        response_p2 = self.client.get(reverse('teacher_list') + '?page=2')
        self.assertEqual(response_p2.status_code, 200)
        self.assertEqual(len(response_p2.context['teachers']), 4)

    def test_teacher_home_and_about_pages(self):
        home_resp = self.client.get(reverse('teacher_home'))
        self.assertEqual(home_resp.status_code, 200)
        self.assertContains(home_resp, "Welcome to the Teacher Management Module")

        about_resp = self.client.get(reverse('teacher_about'))
        self.assertEqual(about_resp.status_code, 200)
        self.assertContains(about_resp, "About the Teacher Management Module")
