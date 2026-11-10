from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')), # Тіл ауыстыруға арналған стандартты URL
]

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', RedirectView.as_view(url='/student/')),
    path('login/', auth_views.LoginView.as_view(template_name='students/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('student/', include('students.urls')),
    path('staff/', include('staff_panel.urls')),  # подругаңның жолы
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

    path('student/', include('students.urls')),