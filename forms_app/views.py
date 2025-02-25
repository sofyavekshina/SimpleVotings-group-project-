import datetime
import uuid
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.contrib.auth.models import User
from forms_app.models import *

def results_general_section(request: HttpRequest, code: str) -> HttpResponse:
    context = {}
    context["general"] = get_general_context(code)
    return render(request, "results_general.html", context)

def results_graphics_section(request: HttpRequest, code: str) -> HttpResponse:
    """view-функция для секции с графиками"""

def results_separate_section(request: HttpRequest, code: str) -> HttpResponse:
    context = {}

    try:
        condition = parse_condition(request.GET.get("condition", "true"))
        context["separate"] = get_separate_context(code, condition)
        answers_count = AnswersOnFormModel.objects.filter(form = FormModel.objects.get(code = code)).count()
        answers_find = len(context["separate"])
        answers_find_percent = answers_find / answers_count * 100
        context["message"] = f"Найдено ответов: {answers_find} ({answers_find_percent:.2f}%)"
    except ValueError as error:
        condition = parse_condition("true")
        context["separate"] = get_separate_context(code, condition)
        context["message"] = str(error)

        return render(request, "results_separate.html", context)

    return render(request, "results_separate.html", context)

def results_page(request: HttpRequest, code: str) -> HttpResponse:
    context = {}
    context["form"] = get_form_context(code)
    return render(request, "results.html", context)