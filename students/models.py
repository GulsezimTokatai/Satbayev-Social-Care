from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


def validate_document(f):
    if not f.name.lower().endswith(('.pdf', '.jpg', '.jpeg', '.png')):
        raise ValidationError("Тек PDF, JPEG, PNG рұқсат етіледі")
    if f.size > 10 * 1024 * 1024:  # шегін кейін бірге бекітеміз
        raise ValidationError("Файл 10 МБ-дан аспауы керек")


class Student(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=255)
    gender = models.CharField(max_length=10, blank=True)
    iin = models.CharField(max_length=12, blank=True)  # кейін шифрлаймыз
    nationality = models.CharField(max_length=50, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    level = models.CharField(max_length=20, blank=True)         # бакалавр/магистр/докторант
    course = models.PositiveSmallIntegerField(default=1)
    payment_type = models.CharField(max_length=20, blank=True)  # грант/ақылы
    institute = models.CharField(max_length=255, blank=True)
    specialty_code = models.CharField(max_length=20, blank=True)
    specialty = models.CharField(max_length=255, blank=True)
    group = models.CharField(max_length=50, blank=True)
    dorm_resident = models.BooleanField(default=False)
    phone = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.full_name


class SocialStatus(models.Model):
    name_kz = models.CharField(max_length=255)
    name_ru = models.CharField(max_length=255, blank=True)
    required_documents = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name_kz


class Application(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Черновик'
        PENDING = 'pending', 'Күтуде'
        REVIEWING = 'reviewing', 'Қаралуда'
        CORRECTION = 'correction', 'Түзету керек'
        APPROVED = 'approved', 'Расталды'
        REJECTED = 'rejected', 'Қабылданбады'

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='applications')
    social_status = models.ForeignKey(SocialStatus, on_delete=models.PROTECT)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    reject_reason = models.TextField(blank=True)
    correction_deadline = models.DateField(null=True, blank=True)


class Document(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='documents')
    file = models.FileField(upload_to='documents/%Y/%m/', validators=[validate_document])
    uploaded_at = models.DateTimeField(auto_now_add=True)