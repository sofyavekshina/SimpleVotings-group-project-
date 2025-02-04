from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User as DjangoUser
from auth.user import User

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
