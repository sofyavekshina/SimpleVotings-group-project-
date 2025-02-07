from django.http import HttpRequest
from django.shortcuts import render, redirect
from django.contrib import messages


def create_voting(request):
    '''создание голосования'''
    return render(request, 'create_voting.html')

def edit_voting(request):
    '''изменение существуещего голосования'''
    return render(request, 'edit_voting.html')

def base(request):
    return render(request, 'base.html')