from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('apply/', views.apply_social_status, name='apply'),
    path('applications/', views.my_applications, name='my_applications'),
    path('discount/', views.apply_discount, name='apply_discount'),
    path('onay/', views.apply_onay, name='apply_onay'),
    path('certificates/', views.request_certificate, name='request_certificate'),
    path('dormitory/', views.dormitory_list, name='dormitory_list'),
    path('stipend-bonus/', views.stipend_bonus, name='stipend_bonus'),
    path('chatbot/', views.chatbot_page, name='chatbot'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
]