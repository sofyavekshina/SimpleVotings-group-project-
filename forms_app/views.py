import datetime
import uuid
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.contrib.auth.models import User
from forms_app.models import AnswersModel, AnswersOnFormModel, FormModel, QuestionModel, get_answers_context, get_form_context

def results_general_section(request: HttpRequest, code: str) -> HttpResponse:
    context = {}
    context["form"] = get_form_context(code)
    return render(request, "results_general.html", context)

def results_graphics_section(request: HttpRequest, code: str) -> HttpResponse:
    """view-функция для секции с графиками"""

def results_separate_section(request: HttpRequest, code: str) -> HttpResponse:
    context = {}
    context["answers"] = get_answers_context(code)
    return render(request, "results_separate.html", context)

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
        question3 = QuestionModel(form = form, text = "Вопрос 3", question_type = "text", is_mandatory = False, options = {})
        form.save()
        question1.save()
        question2.save()
        question3.save()

        form_answer1 = AnswersOnFormModel(form = FormModel.objects.get(code = uuid.UUID(code)), answer_time = datetime.time())
        answer11 = AnswersModel(answer_on_form = form_answer1, question = question1, options = {"Вариант 1": True, "Вариант 2": False, "Вариант 3": False})
        answer12 = AnswersModel(answer_on_form = form_answer1, question = question2, options = {"Вариант 1": True, "Вариант 2": True, "Вариант 3": False})
        answer13 = AnswersModel(answer_on_form = form_answer1, question = question3, options = {"text": "Привет"})
        form_answer1.save()
        answer11.save()
        answer12.save()
        answer13.save()

        form_answer2 = AnswersOnFormModel(form = FormModel.objects.get(code = uuid.UUID(code)), answer_time = datetime.time())
        answer21 = AnswersModel(answer_on_form = form_answer2, question = question1, options = {"Вариант 1": False, "Вариант 2": False, "Вариант 3": True})
        answer22 = AnswersModel(answer_on_form = form_answer2, question = question2, options = {"Вариант 1": True, "Вариант 2": True, "Вариант 3": True})
        answer23 = AnswersModel(answer_on_form = form_answer2, question = question3, options = {"text": "Что-нибудь"})
        form_answer2.save()
        answer21.save()
        answer22.save()
        answer23.save()

        form_answer3 = AnswersOnFormModel(form = FormModel.objects.get(code = uuid.UUID(code)), answer_time = datetime.time())
        answer31 = AnswersModel(answer_on_form = form_answer3, question = question1, options = {"Вариант 1": True, "Вариант 2": True, "Вариант 3": False})
        answer32 = AnswersModel(answer_on_form = form_answer3, question = question2, options = {"Вариант 1": False, "Вариант 2": False, "Вариант 3": True})
        answer33 = AnswersModel(answer_on_form = form_answer3, question = question3, options = {"text": "Какой-то текст"})
        form_answer3.save()
        answer31.save()
        answer32.save()
        answer33.save()
    
    context["form"] = get_form_context(uuid.UUID(code))
    context["answers"] = get_answers_context(uuid.UUID(code))

    print(context["answers"][0]["questions"][0]["type"])

    return render(request, "results.html", context)