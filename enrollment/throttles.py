from rest_framework.throttling import UserRateThrottle


class StudentCreateThrottle(UserRateThrottle):
    scope = 'student_create'


class StudentListThrottle(UserRateThrottle):
    scope = 'student_list'


class StudentAnalyticsThrottle(UserRateThrottle):
    scope = 'student_analytics'
