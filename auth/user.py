"""Авторизация и регистрация"""
from django.contrib.auth.models import User as DjangoUser
from django.http import HttpRequest


class User:
    """Класс пользователя"""
    def __init__(self,djuser: DjangoUser):
        """Если юзера нет, отправляем ошибку"""
        if not isinstance(djuser,DjangoUser):
            raise ValueError("Нулевой или некорректный пользователь")
        self.user: DjangoUser = djuser
    @classmethod
    def auth(cls,login,password) -> "User" | None:
        """Авторизация пользователя. 
        В поле login может быть как имя, так и почта."""
        user = DjangoUser.objects.get(email=login,password=password)
        if user is None:
            user = DjangoUser.objects.get(name=login,password=password)
        if user is not None:
            return cls(user)
        return None
    @classmethod
    def register(cls,name,email,password,is_admin=False) -> "User":
        """Регистрация пользователя"""
        return cls(DjangoUser.objects.create_user(name, email, password,is_superuser=is_admin))
    @classmethod
    def check_session(cls,request: HttpRequest) -> "User" | None:
        """Проверить, залогинен ли уже пользователь."""
        user = request.user
        if not user.is_authenticated:
            return None
        return cls(user)
