from django.http import HttpRequest
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import *
from django.http import Http404
import uuid
import json
def to_vote(request, code):
    '''проголосовать, форма с кодом code'''
    context = {}
    try:
        voting = FormModel.objects.using('test').get(code = uuid.UUID(code))
        context['author_of_voting'] = voting.author
        context['name_of_voting'] = voting.name
        context['description_of_voting'] = voting.description
        i : int = 0
        context['forms'] = []
        forms = QuestionModel.objects.using('test').filter(form_id = voting.id)
        for form in forms:
            options = []
            for i in range(len(form.options)):
                options.append(form.options[f"variant{i + 1}"])
            context['forms'].append({
                'text' : form.text,
                'type' : form.question_type,
                'is_mandatory' : json.dumps(form.is_mandatory),
                'options_count' : len(form.options),
                'options' : options,
                'id' : f'form{form.id}',
            })

    except FormModel.DoesNotExist:
        raise Http404("Page doesn't exist\nCheck yor link")
    except ValueError:
        raise Http404("Your link is incorrect\nCheck your link")
    return render(request, 'voting.html', context)

def base(request):
    return render(request, 'base.html')
