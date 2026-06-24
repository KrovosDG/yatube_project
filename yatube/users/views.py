from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView
from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.core import signing
from .forms import CreationForm

User = get_user_model()

CONFIRM_SALT = 'email-confirm'


class SignUp(CreateView):
    """Страница регистрации — создаём неактивного пользователя и отправляем письмо"""
    form_class = CreationForm
    template_name = 'users/signup.html'

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False  # аккаунт неактивен до подтверждения
        user.save()

        # Генерируем токен с именем пользователя
        token = signing.dumps(user.username, salt=CONFIRM_SALT)
        confirm_url = self.request.build_absolute_uri(
            reverse('users:confirm_email', args=[token])
        )

        send_mail(
            subject='Подтверждение регистрации на AutoGarage',
            message=(
                f'Привет, {user.username}!\n\n'
                f'Для активации аккаунта на AutoGarage перейди по ссылке:\n\n'
                f'{confirm_url}\n\n'
                f'Ссылка действительна 24 часа.\n\n'
                f'— Команда AutoGarage'
            ),
            from_email='noreply@autogarage.ru',
            recipient_list=[user.email],
            fail_silently=False,
        )

        return render(self.request, 'users/confirm_sent.html', {'email': user.email})


def confirm_email(request, token):
    """Активация аккаунта по ссылке из письма"""
    try:
        username = signing.loads(token, salt=CONFIRM_SALT, max_age=86400)
        user = User.objects.get(username=username)
        if not user.is_active:
            user.is_active = True
            user.save()
        return render(request, 'users/confirm_success.html', {'user': user})
    except signing.SignatureExpired:
        return render(request, 'users/confirm_error.html', {'reason': 'Ссылка устарела (прошло более 24 часов).'})
    except (signing.BadSignature, User.DoesNotExist):
        return render(request, 'users/confirm_error.html', {'reason': 'Недействительная ссылка.'})
