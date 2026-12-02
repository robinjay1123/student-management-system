from django.test import TestCase, Client
from django.urls import reverse
from .models import Student

class StudentModelAndCRUDTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.valid_student_data = {
            'student_id': '26-SC-0001',
            'name': 'Juan Dela Cruz',
            'age': 20,
            'course': 'BSIT',
            'year_level': 3,
            'email': 'juan.delacruz@example.com',
            'address': 'San Carlos City, Pangasinan',
        }

    def test_student_list_empty(self):
        response = self.client.get(reverse('student_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No Student Records Found")

    def test_student_create_success(self):
        response = self.client.post(reverse('student_create'), data=self.valid_student_data)
        self.assertRedirects(response, reverse('student_list'))
        self.assertTrue(Student.objects.filter(student_id='26-SC-0001').exists())
        student = Student.objects.get(student_id='26-SC-0001')
        self.assertEqual(student.name, 'Juan Dela Cruz')
        self.assertEqual(student.course, 'BSIT')
        self.assertEqual(student.year_level, 3)
        self.assertEqual(student.address, 'San Carlos City, Pangasinan')

    def test_student_list_displays_all_fields(self):
        student = Student.objects.create(**self.valid_student_data)
        response = self.client.get(reverse('student_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, student.student_id)
        self.assertContains(response, student.name)
        self.assertContains(response, f"{student.age} yrs")
        self.assertContains(response, student.course)
        self.assertContains(response, f"Yr {student.year_level}")
        self.assertContains(response, student.email)
        self.assertContains(response, student.address)

    def test_student_update_success(self):
        student = Student.objects.create(**self.valid_student_data)
        updated_data = self.valid_student_data.copy()
        updated_data['name'] = 'Juan Updated Dela Cruz'
        updated_data['year_level'] = 4
        updated_data['course'] = 'BSCS'

        response = self.client.post(reverse('student_update', kwargs={'pk': student.pk}), data=updated_data)
        self.assertRedirects(response, reverse('student_list'))
        student.refresh_from_db()
        self.assertEqual(student.name, 'Juan Updated Dela Cruz')
        self.assertEqual(student.year_level, 4)
        self.assertEqual(student.course, 'BSCS')

    def test_student_delete_confirm_and_delete(self):
        student = Student.objects.create(**self.valid_student_data)
        # GET confirm delete page
        response = self.client.get(reverse('student_delete', kwargs={'pk': student.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Are you sure you want to permanently delete")
        self.assertContains(response, student.name)
        self.assertContains(response, student.student_id)

        # POST delete
        delete_response = self.client.post(reverse('student_delete', kwargs={'pk': student.pk}))
        self.assertRedirects(delete_response, reverse('student_list'))
        self.assertFalse(Student.objects.filter(pk=student.pk).exists())

    def test_empty_required_fields_fails(self):
        response = self.client.post(reverse('student_create'), data={
            'student_id': '',
            'name': '',
            'age': '',
            'course': '',
            'year_level': '',
            'email': '',
            'address': '',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'name', 'This field is required.')
        self.assertFormError(response.context['form'], 'course', 'This field is required.')
        self.assertFormError(response.context['form'], 'email', 'This field is required.')
        self.assertFormError(response.context['form'], 'address', 'This field is required.')

    def test_student_create_auto_generates_student_id(self):
        data = self.valid_student_data.copy()
        data['student_id'] = ''
        data['email'] = 'newauto@example.com'
        response = self.client.post(reverse('student_create'), data=data)
        self.assertRedirects(response, reverse('student_list'))
        created = Student.objects.get(email='newauto@example.com')
        self.assertTrue(created.student_id.startswith('26-SC-'))

    def test_invalid_email_fails(self):
        data = self.valid_student_data.copy()
        data['email'] = 'invalid-not-an-email'
        response = self.client.post(reverse('student_create'), data=data)
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'email', 'Enter a valid email address.')

    def test_duplicate_student_id_fails(self):
        Student.objects.create(**self.valid_student_data)
        second_student_data = self.valid_student_data.copy()
        second_student_data['email'] = 'other@example.com'
        response = self.client.post(reverse('student_create'), data=second_student_data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue('student_id' in response.context['form'].errors)

    def test_duplicate_email_fails(self):
        Student.objects.create(**self.valid_student_data)
        second_student_data = self.valid_student_data.copy()
        second_student_data['student_id'] = '26-SC-9999'
        response = self.client.post(reverse('student_create'), data=second_student_data)
        self.assertEqual(response.status_code, 200)
        self.assertTrue('email' in response.context['form'].errors)

    def test_invalid_year_level_out_of_range(self):
        # Year level 0
        data_zero = self.valid_student_data.copy()
        data_zero['year_level'] = 0
        response = self.client.post(reverse('student_create'), data=data_zero)
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'year_level', 'Year level must be between 1 and 4.')

        # Year level 5
        data_five = self.valid_student_data.copy()
        data_five['year_level'] = 5
        response = self.client.post(reverse('student_create'), data=data_five)
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'year_level', 'Year level must be between 1 and 4.')

    def test_name_min_length(self):
        data = self.valid_student_data.copy()
        data['name'] = 'A'
        response = self.client.post(reverse('student_create'), data=data)
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'name', 'Name must be at least 2 characters.')

    def test_course_filtering(self):
        Student.objects.create(student_id='IT-01', name='Alice IT', age=20, course='BSIT', year_level=1, email='alice@it.com', address='City')
        Student.objects.create(student_id='CS-01', name='Bob CS', age=21, course='BSCS', year_level=2, email='bob@cs.com', address='City')

        response = self.client.get(reverse('student_list') + '?course=BSIT')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Alice IT')
        self.assertNotContains(response, 'Bob CS')

    def test_pagination_ten_records_per_page(self):
        for i in range(15):
            Student.objects.create(
                student_id=f'23-PAGE-{i:04d}',
                name=f'Student {i}',
                age=20,
                course='BSIT',
                year_level=1,
                email=f'student{i}@test.com',
                address='San Carlos'
            )

        response_p1 = self.client.get(reverse('student_list') + '?page=1')
        self.assertEqual(response_p1.status_code, 200)
        self.assertEqual(len(response_p1.context['students']), 10)

        response_p2 = self.client.get(reverse('student_list') + '?page=2')
        self.assertEqual(response_p2.status_code, 200)
        self.assertEqual(len(response_p2.context['students']), 5)

    def test_student_home_and_about_pages(self):
        home_resp = self.client.get(reverse('student_home'))
        self.assertEqual(home_resp.status_code, 200)
        self.assertContains(home_resp, "Welcome to the Student Management Module")

        about_resp = self.client.get(reverse('student_about'))
        self.assertEqual(about_resp.status_code, 200)
        self.assertContains(about_resp, "About the Student Management Module")
