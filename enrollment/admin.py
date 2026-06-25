from django.contrib import admin

from enrollment.models import Student, StudentAuditTrail

admin.site.register(Student)
admin.site.register(StudentAuditTrail)
