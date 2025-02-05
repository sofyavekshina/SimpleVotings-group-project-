from django.http import HttpRequest
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User as DjangoUser

class User:
    """Класс пользователя"""
    def __init__(self,djuser: DjangoUser):
        """Если юзера нет, отправляем ошибку"""
        if not isinstance(djuser,DjangoUser):
            raise ValueError("Нулевой или некорректный пользователь")
        self.user: DjangoUser = djuser
    @classmethod
    def auth(cls,log_in,password) -> "User" | None:
        """Авторизация пользователя. 
        В поле log_in может быть как имя, так и почта.
        Не сохраняет пользователя в системе (при перезагрузке браузера)"""
        user = DjangoUser.objects.get(email=log_in,password=password)
        if user is None:
            user = DjangoUser.objects.get(username=log_in,password=password)
        if user is not None:
            return cls(user)
        return None
    @classmethod
    def register(cls,name,email,password,is_admin=False) -> "User":
        """Регистрация пользователя и сохранение в БД"""
        a = cls(DjangoUser.objects.create_user(username=name, email=email, 
                                               password=password, is_superuser=is_admin))
        a.user.save()
        return a
    @classmethod
    def check_session(cls,request: HttpRequest) -> "User" | None:
        """Проверить, залогинен ли уже пользователь."""
        user = request.user
        if not user.is_authenticated:
            return None
        return cls(user)
    def login(self,req: HttpRequest) -> None:
        """Сохранить пользователя в системе."""
        login(req,self.user)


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
