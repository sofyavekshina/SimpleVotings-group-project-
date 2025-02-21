import datetime
import uuid
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.contrib.auth.models import User
from forms_app.models import AnswersModel, AnswersOnFormModel, FormModel, QuestionModel, get_form_context, get_general_context, get_separate_context

def results_general_section(request: HttpRequest, code: str) -> HttpResponse:
    context = {}
    context["general"] = get_general_context(code)
    return render(request, "results_general.html", context)

def results_graphics_section(request: HttpRequest, code: str) -> HttpResponse:
    """view-функция для секции с графиками"""

def results_separate_section(request: HttpRequest, code: str) -> HttpResponse:
    context = {}
    context["separate"] = get_separate_context(code)
    return render(request, "results_separate.html", context)

def results_page(request: HttpRequest, code: str) -> HttpResponse:
    context = {}
    context["form"] = get_form_context(code)
    return render(request, "results.html", context)