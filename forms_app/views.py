from django.contrib.auth import login
from django.contrib.auth.models import AnonymousUser, User as DjangoUser
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.urls import reverse
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from forms_site.settings import EMAIL_HOST_USER
from django.contrib.auth import authenticate
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.forms import SetPasswordForm

from django.http import HttpRequest, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import *
from django.http import Http404
import uuid
import json
from datetime import datetime
import os
import django


def voting_page(request):
    '''Отображение голосований, которые он создал с возможностью их сортировки, удаления, создания новой.'''
    selected_option = request.GET.get('sort', 'by_date')
    if isinstance(request.user, AnonymousUser):
        raise Http404
    if request.method == 'POST':
        get_params = request.POST.get("sort")
        delete_id = int(request.POST.get("delete_vote"))
        delete_vote = get_object_or_404(FormModel, id=delete_id)
        delete_vote.delete()
        selected_option = get_params
    context = {
        'selected_option': selected_option,
        'user' : request.user,
        'my_votes' : FormModel.objects.filter(author=request.user),
    }
    if selected_option == 'by_date':
        context['my_votes'] = context['my_votes'].order_by("id")
    else:
        context['my_votes'] = context['my_votes'].order_by("name")
    return render(request, 'voting_page.html', context)


def add_results(code, data):
    '''добавляет в БД данные об голосовании'''
    voting = FormModel.objects.get(code = uuid.UUID(code))
    answer_on_form = AnswersOnFormModel.objects.create(form = voting, answer_time = datetime.now().time().replace(microsecond=0))
    for question in data:
        q = QuestionModel.objects.get(id = question[4:])
        if data[question] is None:
            data[question] = ""
        AnswersModel.objects.create(question = q, answer_on_form = answer_on_form, options = data[question])

def create_context(code):
    '''создает словарик для html-голосования'''
    context = {}
    voting = FormModel.objects.get(code = uuid.UUID(code))
    context['author_of_voting'] = voting.author
    context['name_of_voting'] = voting.name
    context['description_of_voting'] = voting.description
    context['code'] = json.dumps(code)
    context['forms'] = []
    forms = QuestionModel.objects.filter(form_id = voting.id) 
    for form in forms:
        keys = []
        for key in form.options:
            keys.append(key)
        context['forms'].append({
            'text' : form.text,
            'type' : form.question_type,
            'is_mandatory' : json.dumps(form.is_mandatory),
            'options' : form.options,
            'keys' : keys,
            'id' : f'form{form.id}',
        })
    return context

def to_vote(request, code):
    '''проголосовать, форма с кодом code'''
    context = {}
    if request.method == "POST":
        try:
            data = json.loads(request.body)  # Получаем JSON-данные
            add_results(code, data)
            return JsonResponse({"message": "Данные успешно приняты!"})
        except json.JSONDecodeError:
            return JsonResponse({"error": "Неверный JSON"}, status=400)
    try:
        context = create_context(code)
    except FormModel.DoesNotExist:
        raise Http404("Page doesn't exist\nCheck yor link")
    except ValueError:
        raise Http404("Your link is incorrect\nCheck your link")
    return render(request, 'voting.html', context)

def base(request):
    return render(request, 'base.html')

def success(request):
    return render(request, 'success.html')

#-----------------------------------------------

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
