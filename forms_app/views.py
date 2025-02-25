import datetime
import uuid
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.contrib.auth.models import User
from forms_app.models import *
import json
from django.core.exceptions import ValidationError

def results_general_section(request: HttpRequest, code: str) -> HttpResponse:
    context = {}
    context["general"] = get_general_context(code)
    return render(request, "results_general.html", context)

def results_graphics_section(request: HttpRequest, code: str) -> HttpResponse:
    context: dict = {}
    context["diagrams"] = []
    try:
        form: FormModel = FormModel.objects.using("test").filter(code = code)
    except ValidationError:
        raise Http404
    if len(form) == 0:
        raise Http404
    form = form[0]
    questions: QuestionModel = QuestionModel.objects.using("test").filter(form = form)
    pixels_on_one_symbol: int = 42
    min_bar_element_height: int = 20
    min_width_for_diagram: int = 900
    min_height_for_diagram: int = 500
    for index, question in enumerate(questions):
        context_for_question: dict = {}
        context_for_question["div_id"] = "diagram_{}".format(index)
        context_for_question["question_text"] = question.text
        context_for_question["data"] = []
        options: dict = json.loads(question.options)
        if question.question_type == "radio" or question.question_type == "text":
            context_for_question["diagram_type"] = "circle"
            context_for_question["diagram_height"] = max(len(list(options.keys())) * 34, min_height_for_diagram)
            context_for_question["diagram_width"] = min_width_for_diagram
        elif question.question_type == "checkbox":
            context_for_question["diagram_type"] = "bar"
            number_of_symbols: int = 0
            min_value: int = options[list(options.keys())[0]]
            max_value: int = options[list(options.keys())[0]]
            for key in options.keys():
                number_of_symbols += len(key)
                if options[key] < min_value:
                    min_value = options[key]
                if options[key] > max_value:
                    max_value = options[key]
            context_for_question["diagram_width"] = max(number_of_symbols * pixels_on_one_symbol, min_width_for_diagram)
            context_for_question["diagram_height"] = max((max_value - min_value) * min_bar_element_height + 50, min_height_for_diagram)
        for key in options.keys():
            context_for_question_variant: dict[str, str | int] = {}
            context_for_question_variant["option"] = key
            context_for_question_variant["value"] = options[key]
            context_for_question["data"].append(context_for_question_variant)

        context["diagrams"].append(context_for_question)
    return render(request, "results_graphics.html", context)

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