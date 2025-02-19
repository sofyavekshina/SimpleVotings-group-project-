from django.http import HttpRequest, JsonResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import *
from django.http import Http404
import uuid
import json
from datetime import datetime
import os
import django
def add_results(code, data):
    '''добавляет в БД данные об голосовании'''
    voting = FormModel.objects.using('test').get(code = uuid.UUID(code))
    AnswersOnFormModel.objects.using('test').create(form = voting, answer_time = datetime.now().time().replace(microsecond=0))
    for question in data:
        q = QuestionModel.objects.using('test').get(id = question[4:])
        if data[question] is None:
            data[question] = ""
        AnswersModel.objects.using('test').create(question = q, options = data[question])

def create_context(code):
    '''создает словарик для html-голосования'''
    context = {}
    voting = FormModel.objects.using('test').get(code = uuid.UUID(code)) # <- вот тут нужно будет изменить с тетстовой на основную БД
    context['author_of_voting'] = voting.author
    context['name_of_voting'] = voting.name
    context['description_of_voting'] = voting.description
    context['code'] = json.dumps(code)
    context['forms'] = []
    forms = QuestionModel.objects.using('test').filter(form_id = voting.id) # <- вот тут нужно будет изменить с тетстовой на основную БД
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
