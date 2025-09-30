from login_and_register.models import Student
import json

print('STUDENTS_COUNT:', Student.objects.count())
for s in Student.objects.all():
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
