from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


SOCIAL_STATUS_CHOICES = [
    ('orphan', 'Жетім немесе ата-анасының қамқорлығынсыз қалған студент'),
    ('disabled', 'Мүгедектігі бар студент (I, II, III топ / бала күнінен)'),
    ('low_income', 'Аз қамтылған отбасынан шыққан студент'),
    ('many_children', 'Көпбалалы отбасынан шыққан студент'),
    ('single_parent', 'Толық емес отбасынан шыққан студент'),
    ('chernobyl_afghan', 'Чернобыль АЭС немесе Ауған соғысы ардагерлерінің балалары'),
    ('other', 'Басқа да әлеуметтік санаттар'),
]

class Application(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Күтуде'),
        ('reviewing', 'Қаралуда'),
        ('correction', 'Түзету керек'),
        ('approved', 'Расталды'),
        ('rejected', 'Қабылданбады'),
    ]

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='staff_applications', verbose_name="Студент")
    social_status_type = models.CharField(max_length=100, verbose_name="Әлеуметтік санат")
    document_file = models.FileField(upload_to='documents/', verbose_name="Құжат (PDF)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Статусы")
    reject_reason = models.TextField(blank=True, null=True, verbose_name="Себебі / Ескерту")
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name="Берілген уақыты")

    def __str__(self):
        return f"{self.student.username} - {self.social_status_type} ({self.get_status_display()})"


# 2. Реестр кестесі (Расталған студенттер базасы)
class StudentStatusRegistry(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Студент")
    social_status_type = models.CharField(max_length=100, verbose_name="Расталған санаты")
    confirmed_at = models.DateTimeField(auto_now_add=True, verbose_name="Расталған күні")
    campaign_name = models.CharField(max_length=100, verbose_name="Қабылдау кезеңі")

    def __str__(self):
        return f"{self.student.username} — {self.social_status_type}"


# 3. Қызметкердің ішкі жазбасы (Staff Note)
class StaffNote(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='notes', verbose_name="Өтінім")
    staff = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Қызметкер")
    text = models.TextField(verbose_name="Ішкі жазба мәтіні")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Жазылған уақыты")

    def __str__(self):
        return f"Жазба: {self.staff.username} ({self.created_at.strftime('%Y-%m-%d')})"


# 4. Қабылдау кезеңдері (Campaign)
class Campaign(models.Model):
    name = models.CharField(max_length=100, verbose_name="Кезең атауы")
    start_date = models.DateField(verbose_name="Басталу күні")
    end_date = models.DateField(verbose_name="Аяқталу күні")
    is_open = models.BooleanField(default=True, verbose_name="Кезең ашық па?")

    def __str__(self):
        return self.name
    
class BroadcastMessage(models.Model):
    RECIPIENT_CHOICES = [
        ('all', 'Барлық студенттерге'),
        ('category', 'Белгілі бір санаттағы студенттерге'),
        ('single', 'Жеке студентке'),
    ]

    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages', verbose_name="Жіберуші")
    recipient_type = models.CharField(max_length=20, choices=RECIPIENT_CHOICES, default='all', verbose_name="Кімге")
    target_category = models.CharField(max_length=50, blank=True, null=True, choices=SOCIAL_STATUS_CHOICES, verbose_name="Мақсатты санат")
    target_student = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, related_name='received_direct_messages', verbose_name="Мақсатты студент")
    title = models.CharField(max_length=255, verbose_name="Тақырыбы")
    message = models.TextField(verbose_name="Мәтіні")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Жіберілген уақыты")

    def __str__(self):
        return f"{self.title} ({self.get_recipient_type_display()})"


class SocialService(models.Model):
    title = models.CharField(max_length=255, verbose_name="Көмек түрінің атауы")
    description = models.TextField(verbose_name="Сипаттамасы мен шарттары")
    amount_info = models.CharField(max_length=100, blank=True, null=True, verbose_name="Мөлшері / Белгісі (мысалы: 15,000 тг немесе Бос орындар бар)")
    required_documents = models.TextField(blank=True, null=True, verbose_name="Қажетті құжаттар тізімі")
    start_date = models.DateField(blank=True, null=True, verbose_name="Ашылу күні")
    end_date = models.DateField(blank=True, null=True, verbose_name="Жабылу күні")
    is_active = models.BooleanField(default=True, verbose_name="Белсенді (Активті)")
    created_at = models.DateTimeField(auto_now_add=True)

    def is_currently_open(self):
        """Өтінім қабылдау мерзімінің ашық/жабық екенін тексеру"""
        today = timezone.now().date()
        if not self.is_active:
            return False
        if self.start_date and today < self.start_date:
            return False
        if self.end_date and today > self.end_date:
            return False
        return True

    def __str__(self):
        return self.title
