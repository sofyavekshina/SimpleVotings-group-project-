from django.http import HttpRequest
from django.shortcuts import render
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User as DjangoUser
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.urls import reverse
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from forms_site.settings import EMAIL_HOST_USER
from django.contrib.auth import authenticate
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.forms import SetPasswordForm
class UserFunctions:
    """класс - группировка функций. все методы статичны, а значит их можно легко выкинуть из класса."""
    @staticmethod
    def auth(log_in: str,password: str) -> DjangoUser | None:
        """Авторизация пользователя.
        В поле log_in может быть как имя, так и почта.
        Не сохраняет пользователя в системе (при перезагрузке браузера)"""
        user = authenticate(username=log_in, password=password)
        if user is None:
            user = authenticate(email=log_in, password=password)
        return user
    @staticmethod
    def register(name:str,email:str,password:str,is_admin:bool=False) -> DjangoUser:
        """Регистрация пользователя и сохранение в БД"""
        if not is_admin: a = DjangoUser.objects.create_user(username=name, email=email,
                                        password=password)
        else:
            a = DjangoUser.objects.create_superuser(username=name, email=email,
                                        password=password)
        a.save()
        return a
    @staticmethod
    def check_session(request: HttpRequest) -> DjangoUser | None:
        """Проверить, залогинен ли уже пользователь."""
        user = request.user
        if not user.is_authenticated:
            return None
        return user
    @staticmethod
    def login(user: DjangoUser,req: HttpRequest) -> None:
        """Сохранить пользователя в системе."""
        login(req,user)


def login_page(request):
    """Страница входа в систему"""
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user: DjangoUser | None = UserFunctions.auth(username,password)
        if user is None:
            messages.error(request, 'Неправильный логин или пароль')
            return redirect('/login/')

        UserFunctions.login(user,request)
        return redirect('/')

    return render(request, 'login.html')

def register_page(request):
    """Страница регистрации."""
    if request.method == 'POST':
        email = request.POST.get('email')
        username = request.POST.get('username')
        password = request.POST.get('password')

        if DjangoUser.objects.filter(email=email).exists():
            messages.info(request, "Уже есть пользователь с такой почтой!")
            return redirect('/register/')

        UserFunctions.login(UserFunctions.register(username,email,password),request)

        messages.info(request, "Успешно!")
        return redirect('/')

    return render(request, 'register.html')

def forgot_pass(request):
    """Обработка запроса на сброс пароля"""
    if request.method == "POST":
        email = request.POST.get("email")
        try:
            user = DjangoUser.objects.get(email=email)
        except DjangoUser.DoesNotExist:
            messages.error(request, "Такой почты нет в системе")
            return redirect("forgot_pass")

        """Создание токена и ссылки для сброса пароля"""
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        reset_link = request.build_absolute_uri(reverse("pass_reset_confirm", kwargs={"uidb64": uid, "token": token}))

        """Отправка письма"""
        send_mail(
            "Восстановление пароля",
            f"Для сброса пароля перейдите по ссылке: {reset_link}",
            EMAIL_HOST_USER,
            [email],
            fail_silently=False,
        )

        messages.info(request, "Ссылка для сброса пароля отправлена на вашу почту")
        return render(request,"pass_reset_done.html")

    return render(request, "forgot_pass.html")
def pass_reset_confirm(request, uidb64, token):
    """Страница подтверждения сброса пароля."""
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = DjangoUser.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, DjangoUser.DoesNotExist):
        user = None

    # Проверка токена
    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.info(request, "Пароль успешно изменён.")
                return redirect('/login')
        else:
            form = SetPasswordForm(user)

        return render(request, 'pass_reset_confirm.html', {'form': form})
    else:
        messages.error(request, "Ссылка для сброса пароля недействительна.")
        return redirect('forgot_pass')