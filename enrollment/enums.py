from django.db import models


class GradeLevel(models.IntegerChoices):
    FIRST = 1, '1st Grade'
    SECOND = 2, '2nd Grade'
    THIRD = 3, '3rd Grade'
    FOURTH = 4, '4th Grade'
    FIFTH = 5, '5th Grade'
    SIXTH = 6, '6th Grade'
    SEVENTH = 7, '7th Grade'
    EIGHTH = 8, '8th Grade'
    NINTH = 9, '9th Grade'
    TENTH = 10, '10th Grade'
    ELEVENTH = 11, '11th Grade'
    TWELFTH = 12, '12th Grade'
    
    
class StudentAction(models.IntegerChoices):
    CREATED = 1, 'Created'
    UPDATED = 2, 'Updated'
    