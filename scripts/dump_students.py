import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'zigma_project.settings')
django.setup()

from login_and_register.models import Student
from django.contrib.auth.models import User

students = list(Student.objects.all())
print('STUDENT_COUNT:', len(students))
for s in students:
    out = {
        'id': s.id,
        'student_id': s.student_id,
        'user': s.user.username if s.user else None,
        'full_name': s.full_name,
        'dob': s.dob.isoformat() if s.dob else None,
        'department': s.department,
        'address': s.address,
        'photo': s.photo,
        'family': s.family,
    }
    print(json.dumps(out, ensure_ascii=False))

# Also print users without student for debugging
users_without = [u.username for u in User.objects.all() if not hasattr(u, 'student')]
print('USERS_WITHOUT_STUDENT_COUNT:', len(users_without))
if users_without:
    print('USERS_WITHOUT_STUDENT:', users_without)
