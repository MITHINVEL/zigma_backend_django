from django.contrib.auth.models import User
from rest_framework import serializers


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True)
    password2 = serializers.CharField(write_only=True)
    name = serializers.CharField(required=False, allow_blank=True)

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Username already taken")
        return value

    def validate(self, data):
        if data.get('password') != data.get('password2'):
            raise serializers.ValidationError("Passwords do not match")
        return data

    def create(self, validated_data):
        user = User.objects.create_user(username=validated_data['username'], password=validated_data['password'])
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class StudentFormSerializer(serializers.Serializer):
    name = serializers.CharField(required=False, allow_blank=True)
    full_name = serializers.CharField(required=False, allow_blank=True)
    fullName = serializers.CharField(required=False, allow_blank=True)
    dob = serializers.DateField(required=False)
    department = serializers.CharField(required=False, allow_blank=True)
    address = serializers.CharField(required=False, allow_blank=True)
    photo = serializers.CharField(required=False, allow_blank=True)
    family = serializers.JSONField(required=False)

    def update_student(self, student, validated_data):
        name_val = None
        for key in ('name', 'full_name', 'fullName'):
            if key in validated_data:
                val = validated_data.get(key)
                if val not in (None, ''):
                    name_val = val
                    break
                # if present but empty, continue to next variant
        if name_val is not None:
            student.full_name = name_val
        if 'dob' in validated_data:
            student.dob = validated_data.get('dob')
        student.department = validated_data.get(
            'department', student.department
        )
        student.address = validated_data.get('address', student.address)
        if validated_data.get('photo') is not None:
            student.photo = validated_data.get('photo')
        if 'family' in validated_data:
            student.family = validated_data.get('family')
        student.save()
        return student
