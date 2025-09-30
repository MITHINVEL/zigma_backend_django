from django.urls import path
from .views import RegisterView, LoginView, StudentFormView, ProfileView

app_name = 'zigma_backend'

urlpatterns = [
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/profile/', ProfileView.as_view(), name='profile'),
    # accept form posts under auth/ as some clients expect /api/auth/student-form/
    path('auth/student-form/', StudentFormView.as_view(), name='student_form_auth'),
    path('student-form/', StudentFormView.as_view(), name='student_form'),
]
