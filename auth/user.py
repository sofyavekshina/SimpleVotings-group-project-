"""Авторизация и регистрация"""
from django.contrib.auth.models import User as DjangoUser
from django.http import HttpRequest
from django.contrib.auth import login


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
