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
class User:
    """класс - группировка функций. все методы статичны, а значит их можно легко выкинуть из класса."""
    @staticmethod
    def auth(log_in: str,password: str) -> DjangoUser | None:
        """Авторизация пользователя.
        В поле log_in может быть как имя, так и почта.
        Не сохраняет пользователя в системе (при перезагрузке браузера)"""
        try:
            user = DjangoUser.objects.get(email=log_in,password=password)
        except DjangoUser.DoesNotExist:
            try:
                user = DjangoUser.objects.get(username=log_in,password=password)
            except DjangoUser.DoesNotExist:
                return None
        return user
    @staticmethod
    def register(name:str,email:str,password:str,is_admin:bool=False) -> DjangoUser:
        """Регистрация пользователя и сохранение в БД"""
        a = DjangoUser.objects.create_user(username=name, email=email,
                                        password=password, is_superuser=is_admin)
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
        login(user,req)


def login_page(request):
    """Страница входа в систему"""
    try:# убрать после дебага
        if request.method == "POST":
            username = request.POST.get('login')
            password = request.POST.get('password')
            user: DjangoUser | None = User.auth(username,password)
            if user is None:
                messages.error(request, 'Неправильный логин или пароль')
                return redirect('/login/')

            user.login(request)
            return redirect('/')

        return render(request, 'login.html')
    except Exception as e: print(type(e),e) # убрать после дебага

def register_page(request):
    """Страница регистрации."""
    try:# убрать после дебага
        if request.method == 'POST':
            email = request.POST.get('email')
            username = request.POST.get('username')
            password = request.POST.get('password')

            if DjangoUser.objects.filter(email=email).exists():
                messages.info(request, "Уже есть пользователь с такой почтой!")
                return redirect('/register/')

            User.register(username,email,password).login(request)

            messages.info(request, "Успешно!")
            return redirect('/')

        return render(request, 'register.html')
    except Exception as e: print(type(e),e)# убрать после дебага

def forgot_pass(request):
    """Обработка запроса на сброс пароля"""
    try:# убрать после дебага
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
            reset_link = request.build_absolute_uri(reverse("password_reset_confirm", kwargs={"uidb64": uid, "token": token}))

            """Отправка письма"""
            send_mail(
                "Восстановление пароля",
                f"Для сброса пароля перейдите по ссылке: {reset_link}",
                EMAIL_HOST_USER,
                [email],
                fail_silently=False,
            )

            messages.info(request, "Ссылка для сброса пароля отправлена на вашу почту")
            return redirect("password_reset_done")

        return render(request, "forgot_pass.html")
    except Exception as e: print(type(e),e)# убрать после дебага