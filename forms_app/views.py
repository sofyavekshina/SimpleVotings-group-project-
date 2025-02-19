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
    voting = FormModel.objects.using('test').get(code = uuid.UUID(code))
    AnswersOnFormModel.objects.using('test').create(form = voting, answer_time = datetime.now().time().replace(microsecond=0))
    for question in data:
        print(question[4:])
        q = QuestionModel.objects.using('test').get(id = question[4:])
        
        print(type(data[question]))

        #    data[question] = json.dumps(data[question])
        AnswersModel.objects.using('test').create(question = q, options = None)




def to_vote(request, code):
    '''проголосовать, форма с кодом code'''
    context = {}
    if request.method == "POST":
        try:
            data = json.loads(request.body)  # Получаем JSON-данные
            add_results(code, data)
            print(123)
            return JsonResponse({"message": "Данные успешно приняты!"})
        except json.JSONDecodeError:
            return JsonResponse({"error": "Неверный JSON"}, status=400)
    try:
        voting = FormModel.objects.using('test').get(code = uuid.UUID(code)) # <- вот тут нужно будет изменить с тетстовой на основную БД
        context['author_of_voting'] = voting.author
        context['name_of_voting'] = voting.name
        context['description_of_voting'] = voting.description
        context['code'] = json.dumps(code)
        context['forms'] = []
        forms = QuestionModel.objects.using('test').filter(form_id = voting.id) # <- вот тут нужно будет изменить с тетстовой на основную БД
        for form in forms:
            options = []
            keys = []
            for i in range(len(form.options)):
                options.append(form.options[f"variant{i + 1}"])
                keys.append(f"variant{i + 1}")
            context['forms'].append({
                'text' : form.text,
                'type' : form.question_type,
                'is_mandatory' : json.dumps(form.is_mandatory),
                'options' : form.options,
                'keys' : keys,
                'id' : f'form{form.id}',
            })
    except FormModel.DoesNotExist:
        raise Http404("Page doesn't exist\nCheck yor link")
    except ValueError:
        raise Http404("Your link is incorrect\nCheck your link")
    return render(request, 'voting.html', context)

def base(request):
    return render(request, 'base.html')

def success(request):
    return render(request, 'success.html')
