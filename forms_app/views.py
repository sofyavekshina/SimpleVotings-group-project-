import datetime
import uuid
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.contrib.auth.models import User
from forms_app.models import AnswersOnFormModel, FormModel, QuestionModel, get_form_context

def results_test(request: HttpRequest, code: str) -> HttpResponse:
    context = {}

    if User.objects.count() == 0:
        user = User(username = "test_user", password="123456", first_name = "Test", last_name = "User")
        user.save()

    if not FormModel.objects.filter(code = code).exists():
        user = User.objects.get(username = "test_user")
        form = FormModel(name = "Название формы", author = user, description = "Описание формы", code = uuid.UUID(code))
        question1 = QuestionModel(form = form, text = "Вопрос 1", question_type = "radio", is_mandatory = True, options = {"Вариант 1": 88, "Вариант 2": 11, "Вариант 3": 56})
        question2 = QuestionModel(form = form, text = "Вопрос 2", question_type = "checkbox", is_mandatory = True, options = {"Вариант 1": 105, "Вариант 2": 35, "Вариант 3": 71})
        question3 = QuestionModel(form = form, text = "Вопрос 3", question_type = "radio", is_mandatory = False, options = {"Вариант 1": 31, "Вариант 2": 47, "Вариант 3": 17})
        form.save()
        question1.save()
        question2.save()
        question3.save()
    
    # answer = AnswersOnFormModel(form = FormModel.objects.get(code = uuid.UUID(code)), answer_time = datetime.time())
    # answer.save()

    # print(AnswersOnFormModel.objects.filter(form = FormModel.objects.get(code = uuid.UUID(code))).count())
    
    context["form"] = get_form_context(uuid.UUID(code))

    return render(request, "results.html", context)