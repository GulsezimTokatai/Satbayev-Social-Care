from django.contrib.auth.forms import AuthenticationForm, UserCreationForm


class StudentLoginForm(AuthenticationForm):
    error_messages = {
        'invalid_login': 'Логин немесе құпиясөз дұрыс емес. Деректерді тексеріп, қайтадан көріңіз.',
        'inactive': 'Бұл аккаунт өшірілген. Көмек алу үшін әкімшіге жазыңыз.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Логин'
        self.fields['password'].label = 'Құпиясөз'
        self.fields['username'].error_messages['required'] = 'Логиніңізді енгізіңіз.'
        self.fields['password'].error_messages['required'] = 'Құпиясөзіңізді енгізіңіз.'


class StudentRegisterForm(UserCreationForm):
    error_messages = {
        'password_mismatch': 'Құпиясөздер сәйкес келмеді. Екі өріске бірдей құпиясөз енгізіңіз.',
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'Логин'
        self.fields['username'].help_text = 'Латын әріптері мен сандар, 150 таңбаға дейін.'
        self.fields['password1'].label = 'Құпиясөз'
        self.fields['password1'].help_text = 'Кемінде 8 таңба. Тек сандардан тұрмауы керек.'
        self.fields['password2'].label = 'Құпиясөзді қайталаңыз'
        self.fields['password2'].help_text = ''