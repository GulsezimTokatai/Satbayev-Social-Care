from django import forms
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import models as dj_models
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.contrib import messages
from .forms import StudentRegisterForm
from staff_panel.models import Application

FIELD_NAMES = [f.name for f in Application._meta.get_fields()]
OWNER_FIELD = next((n for n in ('student', 'user', 'applicant', 'owner') if n in FIELD_NAMES), None)
FILE_FIELDS = [f.name for f in Application._meta.get_fields() if isinstance(f, dj_models.FileField)]


def user_applications(user):
    """Студент тек өз өтінімдерін көреді."""
    if OWNER_FIELD:
        return Application.objects.filter(**{OWNER_FIELD: user})
    return Application.objects.none()


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        exclude = [n for n in (OWNER_FIELD, 'status', 'created_at', 'updated_at') if n]
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.error_messages['required'] = 'Бұл өрісті толтырыңыз.'

def register(request):
    form = StudentRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Аккаунт жасалды. Енді өтінім бере аласыз.')
        return redirect('students:dashboard')
    return render(request, 'students/register.html', {'form': form})


@login_required
def dashboard(request):
    apps = Application.objects.filter(student=request.user).order_by('-id')
    return render(request, 'students/dashboard.html', {
        'applications': apps[:5],
        'total': apps.count(),
    })


from django.contrib import messages

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect

@login_required
def profile(request):
    user = request.user
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', '').strip()
        user.last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        if email:
            user.email = email
        user.save()
        messages.success(request, 'Профиль деректері сәтті сақталды!')
        return redirect('students:profile')

    return render(request, 'students/profile.html', {'user': user})


@login_required
def apply(request):
    form = ApplicationForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        app = form.save(commit=False)
        if OWNER_FIELD:
            setattr(app, OWNER_FIELD, request.user)
        app.save()
        form.save_m2m()
        messages.success(request, 'Өтінім жіберілді. Статусын "Өтініштер" бөлімінен көре аласыз.')
        return redirect('students:application_detail', pk=app.pk)
    return render(request, 'students/apply.html', {'form': form})


@login_required
def my_applications(request):
    return render(request, 'students/my_applications.html', {
        'applications': user_applications(request.user),
    })


@login_required
def application_detail(request, pk):
    app = get_object_or_404(user_applications(request.user), pk=pk)
    rows, files = [], []
    for f in Application._meta.fields:
        if f.name == OWNER_FIELD or f.name == 'id':
            continue
        value = getattr(app, f.name)
        if f.name in FILE_FIELDS:
            if value:
                files.append((f.verbose_name, f.name))
        else:
            display = getattr(app, f'get_{f.name}_display', None)
            rows.append((f.verbose_name, display() if display else value))
    return render(request, 'students/application_detail.html',
                  {'app': app, 'rows': rows, 'files': files})


@login_required
def application_file(request, pk, field):
    app = get_object_or_404(user_applications(request.user), pk=pk)
    if field not in FILE_FIELDS:
        raise Http404
    f = getattr(app, field)
    if not f:
        raise Http404
    return FileResponse(f.open('rb'))


# ---------- Чат-бот ----------
FAQ = [
    (('құжат', 'документ', 'справк'),
     'Өтінімге жеке куәлік көшірмесі және әлеуметтік статусты растайтын құжат қажет. Нақты тізімді қызметкерден нақтылаңыз.'),
    (('қашан', 'мерзім', 'срок'),
     'Өтінім қызметкермен кезекпен қаралады. Статусты "Менің өтінімдерім" бөлімінен көресіз.'),
    (('қалай', 'как', 'беру', 'подать'),
     'Жоғарғы мәзірдегі "Өтінім беру" бөлімін ашып, форманы толтырып, құжаттарды жүктеңіз.'),
    (('байланыс', 'контакт', 'телефон'),
     'Байланыс деректерін университеттің Social Care қызметінен алуға болады.'),
]


@login_required
@require_POST
def chat_api(request):
    q = (request.POST.get('q') or '').lower().strip()
    if not q:
        return JsonResponse({'a': 'Сұрағыңызды жазыңыз.'})

    if any(w in q for w in ('статус', 'өтінімім', 'заявк', 'қайда')):
        last = user_applications(request.user).order_by('-pk').first()
        if not last:
            return JsonResponse({'a': 'Сізде әзірше өтінім жоқ. "Өтінім беру" бөлімінен жібере аласыз.'})
        display = getattr(last, 'get_status_display', None)
        status = display() if display else 'белгісіз'
        return JsonResponse({'a': f'Соңғы өтініміңіздің (№{last.pk}) статусы: {status}.'})

    for keys, answer in FAQ:
        if any(k in q for k in keys):
            return JsonResponse({'a': answer})
    return JsonResponse({'a': 'Кешіріңіз, түсінбедім. Құжаттар, мерзім, өтінім беру немесе статус туралы сұраңыз.'})

@login_required
def social(request):
    return render(request, 'students/social.html')


@login_required
def psych(request):
    return render(request, 'students/psych.html')


@login_required
def assistant(request):
    return render(request, 'students/assistant.html')

@login_required
def about(request):
    return render(request, 'students/about.html')

@login_required
def design_system(request):
    return render(request, 'students/design_system.html')