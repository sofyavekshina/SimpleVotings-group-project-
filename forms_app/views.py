from django.http import HttpRequest
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User as DjangoUser

class User:
    """класс - группировка функций. все методы статичны, а значит их можно легко выкинуть из класса."""
    @staticmethod
    def auth(log_in: str,password: str) -> DjangoUser | None:
        """Авторизация пользователя.
        В поле log_in может быть как имя, так и почта.
        Не сохраняет пользователя в системе (при перезагрузке браузера)"""
        user = DjangoUser.objects.get(email=log_in,password=password)
        if user is None:
            user = DjangoUser.objects.get(username=log_in,password=password)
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

def register_page(request):
    """Страница регистрации."""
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

def forgot_pass(request):
    """Страница сброса пароля."""
    if request.method == 'POST':
        email = request.POST.get('email')

        if DjangoUser.objects.filter(email=email).exists():
            raise NotImplementedError # почтальон, запингуй когда заработает барахтелка
            messages.info(request, "Ссылка отправлена на почту.")
        else:
            messages.info(request, "Нет такого пользователя.")
        return redirect('/')

    return render(request, 'forgot_pass.html')
