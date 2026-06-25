from django.urls import reverse
from django.contrib.auth.models import User

from rest_framework import status
from rest_framework.test import APITestCase

from enrollment.models import StudentAuditTrail, Student
from enrollment.enums import GradeLevel, StudentAction


class TestStudentEnrollmentFlow(APITestCase):
    def setUp(self):
        self.url = reverse(viewname='student-list')
        self.superuser = User.objects.create_superuser(
            username='root', email='root@test.com', password='@dm!n12421'
        )
        self.client.force_authenticate(user=self.superuser)

    def test_create_student_record(self):
        request_body = {
            "first_name": "Ahmad", "last_name": "Alzoubi", "date_of_birth": "2020-01-17",
            "region": "Amman", "grade_level": GradeLevel.FIRST
        }
        response = self.client.post(path=self.url, data=request_body)

        self.assertEqual(
            response.status_code, status.HTTP_201_CREATED
        )
        student_id = response.data.get('id')
        audit_record = StudentAuditTrail.objects.filter(
                student__id=student_id,
                performed_by=self.superuser,
                action=StudentAction.CREATED
            ).count()
        
        self.assertEqual(audit_record, 1)
        
    def test_create_student_with_incomplete_body(self):
        request_body = {
            "first_name": "Ahmad", "last_name": "Alzoubi", "date_of_birth": "2020-01-17"}
        response = self.client.post(path=self.url, data=request_body)

        self.assertEqual(
            response.status_code, status.HTTP_400_BAD_REQUEST
        )

    def test_update_student_record_with_audit_trail(self):
        create_request_body = {
            "first_name": "Ahmad", "last_name": "Alzoubi", "date_of_birth": "2020-01-17",
            "region": "Amman", "grade_level": GradeLevel.FIRST
        }
        response = self.client.post(path=self.url, data=create_request_body)
        student_id = response.data.get('id')
        student_instance = Student.objects.get(id=student_id)

        student_instance.first_name = 'Mohammad'
        student_instance.save(update_fields=['first_name'])
        
        audit_queryset = StudentAuditTrail.objects.filter(
                student__id=student_id,
                performed_by__isnull=True,
                action=StudentAction.UPDATED
            )
        self.assertEqual(audit_queryset.count(), 1)
        
        audit_metadata = audit_queryset.first().metadata

        self.assertIn('first_name', audit_metadata.keys())
        updated_field = audit_metadata.get('first_name')
        new_value = updated_field.get('new_value')
        old_value = updated_field.get('old_value')
        
        self.assertEqual('Mohammad', new_value)
        self.assertEqual('Ahmad', old_value)
        
    def test_soft_delete_student_record(self):
        create_request_body = {
            "first_name": "Ahmad", "last_name": "Alzoubi", "date_of_birth": "2020-01-17",
            "region": "Amman", "grade_level": GradeLevel.FIRST
        }
        response = self.client.post(path=self.url, data=create_request_body)
        student_id = response.data.get('id')
        student_instance = Student.objects.get(id=student_id)

        student_instance.delete()
        
        self.assertFalse(student_instance.is_active)
        
    def test_get_region_analytics(self):
        # Create multiple student records in different regions
        bulk_objects = list()
        
        bulk_objects.extend(
            (Student(**{
                "first_name": "Ahmad", "last_name": "Alzoubi", "date_of_birth": "2020-01-17",
                "region": "Amman", "grade_level": GradeLevel.FIRST
            }),
            Student(**{
                "first_name": "Sara", "last_name": "Khalil", "date_of_birth": "2019-05-10",
                "region": "Irbid", "grade_level": GradeLevel.SECOND
            }),
            Student(**{
                "first_name": "Omar", "last_name": "Hassan", "date_of_birth": "2021-03-22",
                "region": "Amman", "grade_level": GradeLevel.FIRST
            }))
        )
        Student.objects.bulk_create(bulk_objects)
        
        analytics_url = reverse(viewname='region-analytics')
        response = self.client.get(path=analytics_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        analytics_data = response.data
        
        amman_data = next((record for record in analytics_data if record['region'] == 'Amman'))
        irbid_data = next(record for record in analytics_data if record['region'] == 'Irbid')

        self.assertIsNotNone(amman_data)
        self.assertIsNotNone(irbid_data)
        
        self.assertEqual(amman_data['no_of_students'], 2)
        self.assertEqual(irbid_data['no_of_students'], 1)
        