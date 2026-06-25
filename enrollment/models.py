from uuid_utils.compat import uuid7

from django.db import models
from django.contrib.auth import get_user_model

from enrollment.enums import GradeLevel, StudentAction
from enrollment.managers import ActiveStudentManager

User = get_user_model()


class Student(models.Model):
    id = models.UUIDField(default=uuid7, primary_key=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    date_of_birth = models.DateField()
    grade_level = models.PositiveSmallIntegerField(choices=GradeLevel.choices)
    region = models.CharField(max_length=32)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['-id']),
            models.Index(fields=['is_active']),
        ]
        ordering = ['-id']
        
    # Custom managers for the Student model
    global_objects = models.Manager()
    objects = ActiveStudentManager()

    def delete(self, *args, **kwargs):
        ## Soft delete the student by setting is_active flag to False
        self.is_active = False
        self.save(*args, **kwargs, update_fields=['is_active'])
        
        
class StudentAuditTrail(models.Model):
    id = models.UUIDField(default=uuid7, primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='audit_trails')
    action = models.PositiveSmallIntegerField(choices=StudentAction.choices)
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='performed_actions')
    performed_at = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(blank=True, null=True) # store what fields were changed
    
    class Meta:
        indexes = [
            models.Index(fields=['-id']),
        ]
        ordering = ['-id']