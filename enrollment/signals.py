from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.forms import model_to_dict

from django_currentuser.middleware import get_current_authenticated_user

from enrollment.models import Student, StudentAuditTrail
from enrollment.enums import StudentAction


@receiver(pre_save, sender=Student)
def capture_student_changes(sender, instance, **kwargs):
    """Signal to capture changes made to a Student instance before saving."""
    if not instance._state.adding:
        # use the global objects manager in case the student is going to be restored after soft deletion.
        student = Student.global_objects.get(id=instance.id)
        instance.original_values = model_to_dict(student, exclude=['id', 'date_of_birth'])


@receiver(post_save, sender=Student)
def create_student_audit_trail(sender, instance, created, **kwargs):
    """
    Signal to create an audit trail whenever a Student instance is created or updated,
    And compares the original values with the new values to capture what fields were changed.
    """
    metadata = {}
    action = StudentAction.CREATED if created else StudentAction.UPDATED

    if not created:
        action = StudentAction.UPDATED
        original_values = instance.original_values
        
        for field_name, old_value in original_values.items():
            new_value = getattr(instance, field_name, None)
            
            if old_value != new_value:
                metadata[field_name]= {"old_value": old_value, "new_value": new_value}

    StudentAuditTrail.objects.create(
        student=instance,
        action=action,
        performed_by=get_current_authenticated_user(),
        metadata=metadata
    )
    