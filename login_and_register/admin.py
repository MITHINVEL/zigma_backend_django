from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'user', 'full_name', 'department')
    search_fields = ('user__username', 'full_name', 'department')
    list_display_links = ('student_id', 'user')
