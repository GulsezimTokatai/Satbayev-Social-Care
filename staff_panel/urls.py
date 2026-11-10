from django.urls import path
from . import views

app_name = 'staff_panel'

urlpatterns = [
    path('dashboard/', views.staff_dashboard, name='dashboard'),
    path('applications/', views.applications_list, name='applications_list'),
    path('applications/<int:pk>/', views.application_detail, name='application_detail'),
    path('registry/', views.student_registry_view, name='student_registry'),
    path('statistics/', views.statistics_view, name='statistics'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('services/settings/', views.services_settings_view, name='services_settings'),
    path('services/delete/<int:pk>/', views.delete_service_view, name='delete_service'),
]