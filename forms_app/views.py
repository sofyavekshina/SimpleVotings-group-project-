from django.http import HttpRequest
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import *
from django.http import Http404
import uuid
def to_vote(request, code):
    '''проголосовать, форма с кодом code'''
    context = {}
    try:
        voting = FormModel.objects.using('test').get(code = uuid.UUID(code))
        context['author_of_voting'] = voting.author
        context['name_of_voting'] = voting.name
        context['description_of_voting'] = voting.description
    except FormModel.DoesNotExist:
        raise Http404("Page doesn't exist\nCheck yor link")
    return render(request, 'voting.html', context)
