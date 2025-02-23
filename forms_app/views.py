from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User as DjangoUser
from django.http import HttpResponse
import uuid
from .models import FormModel, QuestionModel, AnswersModel, AnswersOnFormModel

@login_required
def profile_view(request):
    return render(request, "profile.html")

# Модели перенесены во views.py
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