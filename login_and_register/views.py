from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView

from .serializers import RegisterSerializer, LoginSerializer
from .models import Student
from .serializers import StudentFormSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.permissions import IsAuthenticated
import base64


class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        user = serializer.save()
        # create Token
        token, _ = Token.objects.get_or_create(user=user)
        # create or get Student record with student_id = user.id and optional name
        name = serializer.validated_data.get('name') if hasattr(serializer, 'validated_data') else None
        student, _ = Student.objects.get_or_create(user=user, defaults={'student_id': user.id, 'full_name': name})

        student_data = {
            'student_id': student.student_id,
            'full_name': student.full_name,
            'dob': student.dob.isoformat() if student.dob else None,
            'department': student.department,
            'address': student.address,
            'photo': student.photo,
            'family': student.family,
        }
        return Response({'token': token.key, 'student_id': user.id, 'student': student_data}, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        user = authenticate(username=username, password=password)
        if user is None:
            return Response({'detail': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

        token, _ = Token.objects.get_or_create(user=user)
        # ensure student exists (handle missing related object)
        try:
            student = user.student
        except Student.DoesNotExist:
            student, _ = Student.objects.get_or_create(user=user, defaults={'student_id': user.id})

        # build student dict similar to profile
        student_data = {
            'student_id': student.student_id,
            'full_name': student.full_name,
            'dob': student.dob.isoformat() if student.dob else None,
            'department': student.department,
            'address': student.address,
            'photo': student.photo,
            'family': student.family,
        }

        return Response({'token': token.key, 'student_id': student.student_id, 'student': student_data}, status=status.HTTP_200_OK)


class StudentFormView(APIView):
    # We allow authentication via the Authorization header (Token ...) or
    # a form field named 'token' for clients that cannot set headers.
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    def _get_user_from_request(self, request):
        user = None
        if request.user and request.user.is_authenticated:
            return request.user
        # Check Authorization header
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        token_key = None
        if auth_header.startswith('Token '):
            token_key = auth_header.split(' ', 1)[1].strip()
        # Also accept token in the POST/PUT/PATCH body (form field named 'token')
        if not token_key:
            token_key = request.data.get('token') or request.POST.get('token')
        if token_key:
            try:
                token = Token.objects.get(key=token_key)
                return token.user
            except Token.DoesNotExist:
                return None
        return None

    def _handle_uploaded_photo(self, request, data):
        uploaded_photo = None
        if hasattr(request, 'FILES') and 'photo' in request.FILES:
            uploaded_photo = request.FILES['photo']
        if not uploaded_photo and hasattr(request, 'FILES') and 'photo_file' in request.FILES:
            uploaded_photo = request.FILES['photo_file']
        if uploaded_photo is not None:
            try:
                content = uploaded_photo.read()
                mime = getattr(uploaded_photo, 'content_type', 'application/octet-stream')
                b64 = base64.b64encode(content).decode('utf-8')
                data['photo'] = f"data:{mime};base64,{b64}"
            except Exception:
                pass

    def _serialize_student(self, student):
        return {
            'student_id': student.student_id,
            'full_name': student.full_name,
            'dob': student.dob.isoformat() if student.dob else None,
            'department': student.department,
            'address': student.address,
            'photo': student.photo,
            'family': student.family,
        }

    def post(self, request):
        # Attempt to determine the user: prefer DRF authentication (request.user),
        # but fall back to a token passed in the form data if present.
        user = self._get_user_from_request(request)
        if not user:
            return Response({'detail': 'Authentication credentials were not provided or invalid.'}, status=status.HTTP_401_UNAUTHORIZED)

        data = request.data.copy()
        self._handle_uploaded_photo(request, data)

        serializer = StudentFormSerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        student, _ = Student.objects.get_or_create(user=user, defaults={'student_id': user.id, 'full_name': user.username})
        student = serializer.update_student(student, serializer.validated_data)
        return Response({'detail': 'Student form saved', 'student': self._serialize_student(student)}, status=status.HTTP_200_OK)

    def get(self, request):
        """Allow GET on the student-form endpoint to return the user's saved student data.

        Some clients are calling /student-form/ with GET to fetch profile data. The
        canonical profile endpoint is `/api/auth/profile/`, but supporting GET here
        avoids 405 errors for those clients.
        """
        user = None
        # prefer DRF auth
        if request.user and request.user.is_authenticated:
            user = request.user
        else:
            user = self._get_user_from_request(request)

        if not user:
            return Response({'detail': 'Authentication credentials were not provided or invalid.'}, status=status.HTTP_401_UNAUTHORIZED)

        try:
            student = user.student
        except Student.DoesNotExist:
            student, _ = Student.objects.get_or_create(user=user, defaults={'student_id': user.id, 'full_name': user.username})

        return Response(self._serialize_student(student), status=status.HTTP_200_OK)

    def put(self, request):
        # treat PUT as full update (but we still accept partial-like behavior)
        user = self._get_user_from_request(request)
        if not user:
            return Response({'detail': 'Authentication credentials were not provided or invalid.'}, status=status.HTTP_401_UNAUTHORIZED)

        data = request.data.copy()
        self._handle_uploaded_photo(request, data)

        serializer = StudentFormSerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        student, _ = Student.objects.get_or_create(user=user, defaults={'student_id': user.id, 'full_name': user.username})
        student = serializer.update_student(student, serializer.validated_data)
        return Response({'detail': 'Student form updated', 'student': self._serialize_student(student)}, status=status.HTTP_200_OK)

    def patch(self, request):
        # partial update: accept partial fields
        user = self._get_user_from_request(request)
        if not user:
            return Response({'detail': 'Authentication credentials were not provided or invalid.'}, status=status.HTTP_401_UNAUTHORIZED)

        data = request.data.copy()
        self._handle_uploaded_photo(request, data)

        # allow partial: use serializer but don't require all fields
        serializer = StudentFormSerializer(data=data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        student, _ = Student.objects.get_or_create(user=user, defaults={'student_id': user.id, 'full_name': user.username})
        student = serializer.update_student(student, serializer.validated_data)
        return Response({'detail': 'Student form patched', 'student': self._serialize_student(student)}, status=status.HTTP_200_OK)


class ProfileView(APIView):
    """Return authenticated user's profile and student data."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        # gather basic user info
        profile = {
            'username': user.username,
            'email': user.email,
        }

        # attempt to attach student info if present
        try:
            student = user.student
            profile.update({
                'student_id': student.student_id,
                'full_name': student.full_name,
                'dob': student.dob.isoformat() if student.dob else None,
                'department': student.department,
                'address': student.address,
                'photo': student.photo,
                'family': student.family,
            })
        except Exception:
            # no student record yet
            profile.update({
                'student_id': None,
                'full_name': None,
                'dob': None,
                'department': None,
                'address': None,
                'photo': None,
                'family': None,
            })

        return Response(profile, status=status.HTTP_200_OK)
