from django.shortcuts import render
from .models import Application, StudentStatusRegistry
from django.shortcuts import render, get_object_or_404, redirect
from .models import Application, StaffNote
import csv
from django.http import HttpResponse
from django.shortcuts import render
from .models import Application, SOCIAL_STATUS_CHOICES
import json
from django.contrib.auth.models import User
from .models import Application, BroadcastMessage, SOCIAL_STATUS_CHOICES
from django.db import models
from django.utils import timezone
from django.shortcuts import render, redirect, get_object_or_404
from .models import SocialService

def student_registry_view(request):
    applications = Application.objects.all()
    selected_categories = request.GET.getlist('categories')
    if selected_categories:
        applications = applications.filter(social_status_type__in=selected_categories)

    # Excel (CSV) форматына жүктеу сұранысы
    if 'export' in request.GET:
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="student_registry.csv"'
        
        # Excel дұрыс оқуы үшін BOM қосамыз
        response.write('\ufeff'.encode('utf8'))
        
        writer = csv.writer(response)
        writer.writerow(['ID', 'Студент аты-жөні', 'Email', 'Әлеуметтік санаты', 'Статусы', 'Берілген уақыты'])
        
        for app in applications:
            writer.writerow([
                app.id,
                app.student.get_full_name() or app.student.username,
                app.student.email,
                app.get_social_status_type_display(),
                app.get_status_display(),
                app.submitted_at.strftime('%Y-%m-%d %H:%M')
            ])
        return response

    context = {
        'applications': applications,
        'social_status_choices': SOCIAL_STATUS_CHOICES,
        'selected_categories': selected_categories,
    }
    return render(request, 'staff/student_registry.html', context)

def staff_dashboard(request):
    total_applications = Application.objects.count()
    pending_count = Application.objects.filter(status='pending').count()
    approved_count = Application.objects.filter(status='approved').count()
    rejected_count = Application.objects.filter(status='rejected').count()
    
    recent_applications = Application.objects.order_by('-submitted_at')[:5]

    context = {
        'total_applications': total_applications,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count,
        'recent_applications': recent_applications,
    }
    # МЫНА ЖЕРДЕ 'staff_panel/staff_dashboard.html' орнына 'staff/staff_dashboard.html' деп жазасыз:
    return render(request, 'staff/staff_dashboard.html', context)

def applications_list(request):
    applications = Application.objects.all().order_by('-submitted_at')
    return render(request, 'staff/applications_list.html', {
        'applications': applications
    })

def application_detail(request, pk):
    application = get_object_or_404(Application, pk=pk)
    
    if request.method == 'POST':
        # Статусты және студентке жіберілетін ескертуді сақтау
        new_status = request.POST.get('status')
        note_text = request.POST.get('note_text')
        
        if new_status:
            application.status = new_status
            application.save()
            
        if note_text:
            # Студентке немесе ішкі жүйеге ескерту жазу (StaffNote моделі арқылы)
            StaffNote.objects.create(
                application=application,
                staff=request.user,
                text=note_text
            )
            
        return redirect('staff_panel:application_detail', pk=application.pk)

    context = {
        'application': application,
    }
    return render(request, 'staff/application_detail.html', context)
def statistics_view(request):
    total_applications = Application.objects.count()
    
    # Статустар бойынша есептеу
    approved_count = Application.objects.filter(status='approved').count()
    pending_count = Application.objects.filter(status='pending').count()
    rejected_count = Application.objects.filter(status='rejected').count()
    incomplete_count = Application.objects.filter(status='incomplete').count()
    
    # Расталу пайызы
    approval_rate = round((approved_count / total_applications * 100), 1) if total_applications > 0 else 0

    # Әлеуметтік санаттар бойынша есептеу
    category_stats = []
    category_labels = []
    category_data = []

    for key, label in SOCIAL_STATUS_CHOICES:
        count = Application.objects.filter(social_status_type=key).count()
        percentage = round((count / total_applications * 100), 1) if total_applications > 0 else 0
        
        category_stats.append({
            'label': label,
            'count': count,
            'percentage': percentage
        })
        category_labels.append(label)
        category_data.append(count)

    context = {
        'total_applications': total_applications,
        'approved_count': approved_count,
        'pending_count': pending_count,
        'rejected_count': rejected_count,
        'incomplete_count': incomplete_count,
        'approval_rate': approval_rate,
        'category_stats': category_stats,
        'category_labels_json': json.dumps(category_labels),
        'category_data_json': json.dumps(category_data),
        'status_data_json': json.dumps([approved_count, pending_count, incomplete_count, rejected_count]),
    }
    return render(request, 'staff/statistics.html', context)
def notifications_view(request):
    # Жіберілген барлық хабарламалар тізімі
    messages_list = BroadcastMessage.objects.order_by('-created_at')
    # Студенттер тізімі
    students = User.objects.filter(is_staff=False)
    
    if request.method == 'POST':
        recipient_type = request.POST.get('recipient_type')
        title = request.POST.get('title')
        message = request.POST.get('message')
        
        target_category = request.POST.get('target_category') if recipient_type == 'category' else None
        target_student_id = request.POST.get('target_student') if recipient_type == 'single' else None
        
        target_student = User.objects.filter(id=target_student_id).first() if target_student_id else None

        BroadcastMessage.objects.create(
            sender=request.user,
            recipient_type=recipient_type,
            target_category=target_category,
            target_student=target_student,
            title=title,
            message=message
        )
        return redirect('staff_panel:notifications')

    context = {
        'messages_list': messages_list,
        'students': students,
        'social_status_choices': SOCIAL_STATUS_CHOICES,
    }
    return render(request, 'staff/notifications.html', context)

def services_settings_view(request):
    services = SocialService.objects.all().order_by('-id')
    
    if request.method == 'POST':
        service_id = request.POST.get('service_id')
        title = request.POST.get('title')
        description = request.POST.get('description')
        amount_info = request.POST.get('amount_info')
        required_documents = request.POST.get('required_documents')
        start_date = request.POST.get('start_date') or None
        end_date = request.POST.get('end_date') or None
        is_active = request.POST.get('is_active') == 'on'

        if service_id:
            service = get_object_or_404(SocialService, id=service_id)
            service.title = title
            service.description = description
            service.amount_info = amount_info
            service.required_documents = required_documents
            service.start_date = start_date
            service.end_date = end_date
            service.is_active = is_active
            service.save()
        else:
            SocialService.objects.create(
                title=title,
                description=description,
                amount_info=amount_info,
                required_documents=required_documents,
                start_date=start_date,
                end_date=end_date,
                is_active=is_active
            )
        return redirect('staff_panel:services_settings')

    return render(request, 'staff/services_settings.html', {'services': services})

def delete_service_view(request, pk):
    service = get_object_or_404(SocialService, pk=pk)
    service.delete()
    return redirect('staff_panel:services_settings')