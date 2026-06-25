from django.urls import path

from enrollment.views import StudentListCreateView, RegionAnalyticsAPIView, StudentDeleteView


urlpatterns = [
    path('students/', StudentListCreateView.as_view(), name='student-list'),
    path('students/<uuid:student_id>/', StudentDeleteView.as_view(), name='student-delete'),
    path('regions/analytics/', RegionAnalyticsAPIView.as_view(), name='region-analytics'),
]
