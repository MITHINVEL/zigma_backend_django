import os
import sys
import json

# configure Django settings and path
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'zigma_project.settings')
sys.path.insert(0, r'd:\zigma_interview')
import django
django.setup()

from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.test import APIRequestFactory, force_authenticate
from login_and_register.views import StudentFormView

username = 'simulate_user'
password = 'TestPass123'
user, created = User.objects.get_or_create(username=username)
if created:
    user.set_password(password)
    user.save()

token, _ = Token.objects.get_or_create(user=user)

# sample payload the frontend would send
payload = {
    'name': 'Sim Test',
    'dob': '2000-01-01',
    'department': 'Computer Science',
    'address': 'Test Addr',
    'family': [{'name': 'Raja', 'relation': 'Father', 'phone': '9999999999'}]
}

factory = APIRequestFactory()
request = factory.post('/api/student-form/', payload, format='json')
# attach authentication
force_authenticate(request, user=user, token=token)

view = StudentFormView.as_view()
response = view(request)

print('HTTP', response.status_code)
print(json.dumps(response.data, indent=2, default=str))

# reload student from db and print fields
student = user.student
print('\nDB student:')
print('full_name:', student.full_name)
print('dob:', student.dob)
print('department:', student.department)
print('address:', student.address)
print('family:', student.family)
print('token:', token.key)
