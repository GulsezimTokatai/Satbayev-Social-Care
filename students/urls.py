from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views

app_name = 'students'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', LoginView.as_view(template_name='students/login.html'), name='login'),
    path('logout/', LogoutView.as_view(next_page='students:login'), name='logout'),
    path('register/', views.register, name='register'),

    path('profile/', views.profile, name='profile'),
    path('apply/', views.apply, name='apply'),
    path('applications/', views.my_applications, name='my_applications'),
    path('applications/<int:pk>/', views.application_detail, name='application_detail'),
    path('applications/<int:pk>/file/<str:field>/', views.application_file, name='application_file'),
    path('social/', views.social, name='social'),
    path('psych/', views.psych, name='psych'),
    path('assistant/', views.assistant, name='assistant'),
    path('about/', views.about, name='about'),
    path('chat/', views.chat_api, name='chat_api'),
]