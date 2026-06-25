from django.db.models import Count

from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from enrollment.serializers import StudentSerializer
from enrollment.models import Student
from enrollment.tasks import send_confirmation_email
from enrollment.throttles import StudentCreateThrottle, StudentAnalyticsThrottle, StudentListThrottle


class StudentListCreateView(generics.ListCreateAPIView):
    """API view to list all students and create a new student."""
    serializer_class = StudentSerializer
    queryset = Student.objects.all()

    def get_throttles(self):
        """Selecting the appropriate throttle class based on the request method."""
        if self.request.method == 'POST':
            return [StudentCreateThrottle()]
        return [StudentListThrottle()]

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        send_confirmation_email.delay()
        return response
        
    
class RegionAnalyticsAPIView(APIView):
    """API view to get the number of students in each region."""
    throttle_classes = [StudentAnalyticsThrottle]
    
    def get(self, request):
        queryset = Student.objects.values('region').annotate(no_of_students=Count('id'))
        return Response(queryset, status=status.HTTP_200_OK)
    
    
class StudentDeleteView(generics.DestroyAPIView):
    """API view to soft delete a student by marking him as inactive."""
    queryset = Student.objects.all()
    lookup_field = 'pk'
    lookup_url_kwarg = 'student_id'
    