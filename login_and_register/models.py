from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student')
    student_id = models.PositiveIntegerField(unique=True)
    full_name = models.CharField(max_length=255, blank=True, null=True)
    dob = models.DateField(blank=True, null=True)
    department = models.CharField(max_length=255, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    # Use CharField for photo (URL or base64) to avoid Pillow dependency in dev
    photo = models.CharField(max_length=1000, blank=True, null=True)
    family = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f"Student {self.student_id} ({self.user.username})"


@receiver(post_save, sender=User)
def create_student_for_user(sender, instance, created, **kwargs):
    """Ensure a Student row exists for each new User."""
    if created:
        # use get_or_create to avoid duplicates
        # set full_name default to user's first+last name or username so admin/UI shows a name
        default_name = (instance.get_full_name() or instance.username)
        Student.objects.get_or_create(
            user=instance,
            defaults={'student_id': instance.id, 'full_name': default_name}
        )
