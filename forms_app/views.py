from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User as DjangoUser
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.http import HttpResponse, JsonResponse, HttpRequest, Http404
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.contrib.auth.forms import SetPasswordForm
from django.urls import reverse
from forms_site.settings import EMAIL_HOST_USER
from .models import FormModel, QuestionModel, AnswersModel, AnswersOnFormModel
import uuid
import json
from datetime import datetime
from django.contrib.auth.forms import UserChangeForm
from django.contrib.auth import update_session_auth_hash

@login_required
def profile_view(request):
    user = request.user

    # Обработка POST-запроса для изменения имени или почты
    if request.method == 'POST':
        new_username = request.POST.get('username')
        if new_username and new_username != user.username:
            user.username = new_username
            user.save()
            messages.success(request, 'Ваше имя успешно обновлено!')
        else:
            messages.error(request, 'Имя не изменилось или уже такое же.')

        new_email = request.POST.get('email')
        if new_email and new_email != user.email:
            user.email = new_email
            user.save()
            messages.success(request, 'Ваша почта успешно обновлена!')
        else:
            messages.error(request, 'Почта не изменена или уже такая же.')


        # Обновляем объект пользователя с новыми значениями
        user.refresh_from_db()  # Это обновляет объект из базы данных

        # Для отладки, чтобы проверить, что запрос проходит корректно
        print(f"Updated Username: {user.username}, Updated Email: {user.email}")

        return redirect('profile')  # Перенаправляем на страницу профиля после сохранения изменений

    # Возвращаем шаблон с данными пользователя
    return render(request, 'profile.html', {'user': user})

    

class FormModelView:
    """Модель формы"""
    author = DjangoUser
    name = str
    description = str
    code = uuid.uuid4()

class QuestionModelView:
    """Модель вопроса"""
    form = FormModel
    text = str
    question_type = str
    is_mandatory = bool
    options = dict

class AnswersModelView:
    """Модель ответа"""
    question = QuestionModel
    options = dict

class AnswersOnFormModelView:
    """Модель ответа на форму"""
    form = FormModel
    answer_time = str

class UserFunctions:
    """Класс - группировка функций. Все методы статичны."""
    @staticmethod
    def auth(log_in: str, password: str) -> DjangoUser | None:
        """Авторизация пользователя."""
        user = authenticate(username=log_in, password=password)
        if user is None:
            user = authenticate(email=log_in, password=password)
        return user
    
    @staticmethod
    def register(name: str, email: str, password: str, is_admin: bool = False) -> DjangoUser:
        """Регистрация пользователя и сохранение в БД."""
        if not is_admin:
            a = DjangoUser.objects.create_user(username=name, email=email, password=password)
        else:
            a = DjangoUser.objects.create_superuser(username=name, email=email, password=password)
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
    def login(user: DjangoUser, req: HttpRequest) -> None:
        """Сохранить пользователя в системе."""
        login(req, user)

def add_results(code, data):
    """Добавляет в БД данные о голосовании"""
    voting = FormModel.objects.get(code=uuid.UUID(code))
    answer_on_form = AnswersOnFormModel.objects.create(
        form=voting, answer_time=datetime.now().time().replace(microsecond=0)
    )
    for question in data:
        q = QuestionModel.objects.get(id=question[4:])
        AnswersModel.objects.create(
            question=q, answer_on_form=answer_on_form, options=data.get(question, "")
        )

def create_context(code):
    """Создает словарь для HTML-голосования"""
    context = {}
    voting = FormModel.objects.get(code=uuid.UUID(code))
    context['author_of_voting'] = voting.author
    context['name_of_voting'] = voting.name
    context['description_of_voting'] = voting.description
    context['code'] = json.dumps(code)
    context['forms'] = []
    forms = QuestionModel.objects.filter(form_id=voting.id)
    for form in forms:
        keys = list(form.options.keys())
        context['forms'].append({
            'text': form.text,
            'type': form.question_type,
            'is_mandatory': json.dumps(form.is_mandatory),
            'options': form.options,
            'keys': keys,
            'id': f'form{form.id}',
        })
    return context

def to_vote(request, code):
    """Проголосовать, форма с кодом code"""
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            add_results(code, data)
            return JsonResponse({"message": "Данные успешно приняты!"})
        except json.JSONDecodeError:
            return JsonResponse({"error": "Неверный JSON"}, status=400)
    try:
        context = create_context(code)
    except FormModel.DoesNotExist:
        raise Http404("Page doesn't exist. Check your link.")
    except ValueError:
        raise Http404("Your link is incorrect. Check your link.")
    return render(request, 'voting.html', context)

def base(request):
    return render(request, 'base.html')

def success(request):
    return render(request, 'success.html')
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
        user = DjangoUser.objects.create_user(username=username, email=email, password=password)
        login(request, user)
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
        token = default_token_generator.make_token(user)
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        reset_link = request.build_absolute_uri(reverse("pass_reset_confirm", kwargs={"uidb64": uid, "token": token}))
        send_mail("Восстановление пароля", f"Для сброса пароля перейдите по ссылке: {reset_link}", EMAIL_HOST_USER, [email], fail_silently=False)
        messages.info(request, "Ссылка для сброса пароля отправлена на вашу почту")
        return render(request, "pass_reset_done.html")
    return render(request, "forgot_pass.html")

def pass_reset_confirm(request, uidb64, token):
    """Страница подтверждения сброса пароля."""
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = DjangoUser.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, DjangoUser.DoesNotExist):
        user = None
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