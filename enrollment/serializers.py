from dateutil.relativedelta import relativedelta

from django.utils import timezone

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from enrollment.models import Student


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ("id", "first_name", "last_name", "date_of_birth", "grade_level", "region")
        
    def validate(self, attrs):
        date_of_birth = attrs.get('date_of_birth')
        grade_level = attrs.get('grade_level')
            
        if date_of_birth > timezone.localdate():
            raise ValidationError({"date_of_birth": "Date of birth cannot be in the future."})

        # Calculate the student's age based on the date of birth
        student_age = relativedelta(dt1=timezone.localdate(), dt2=date_of_birth).years

        # Validate that the grade level is appropriate for the student's age
        # ex valid grade levels for a 6-year-old would be 1st or 2nd grade
        if student_age not in (grade_level + 4, grade_level + 5):
            raise ValidationError({'grade_level': "Invalid grade level for the given date of birth."})
        
        return attrs
    
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        representation['grade_level'] = instance.get_grade_level_display()
        return representation
    