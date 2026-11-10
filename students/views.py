from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required

def dashboard(request):
    return render(request, 'students/dashboard.html')

@login_required
def apply_social_status(request):
    return render(request, 'students/apply_social_status.html')

@login_required
def my_applications(request):
    return render(request, 'students/my_applications.html')

@login_required
def apply_discount(request):
    return render(request, 'students/apply_discount.html')

@login_required
def apply_onay(request):
    return render(request, 'students/apply_onay.html')

@login_required
def request_certificate(request):
    return render(request, 'students/request_certificate.html')

@login_required
def dormitory_list(request):
    return render(request, 'students/dormitory_list.html')

@login_required
def stipend_bonus(request):
    return render(request, 'students/stipend_bonus.html')

@login_required
def chatbot_page(request):
    return render(request, 'students/chatbot.html')

def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('students:dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'students/login.html', {'form': form})

def user_logout(request):
    logout(request)
    return redirect('students:login')