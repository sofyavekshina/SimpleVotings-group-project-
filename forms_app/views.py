from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

def results_page(request: HttpRequest) -> HttpResponse:
    context = {
        "form" : {
            "name" : "Название",
            "author": "Автор",
            "description": "Описание",
            "questions": [
                {
                    "name": "Вопрос1",
                    "options" : [
                        {
                            "name": "Опция1",
                            "voted": 33
                        },
                        {
                            "name": "Опция2",
                            "voted": 47
                        },
                        {
                            "name": "Опция3",
                            "voted": 20
                        },
                    ]
                },
                {
                    "name": "Вопрос2",
                    "options" : [
                        {
                            "name": "Опция1",
                            "voted": 77
                        },
                        {
                            "name": "Опция2",
                            "voted": 55
                        },
                        {
                            "name": "Опция3",
                            "voted": 67
                        },
                    ]
                },
                {
                    "name": "Вопрос3",
                    "options" : [
                        {
                            "name": "Опция1",
                            "voted": 7
                        },
                        {
                            "name": "Опция2",
                            "voted": 5
                        },
                        {
                            "name": "Опция3",
                            "voted": 8
                        },
                    ]
                },
            ]
        }
    }
    return render(request, "results.html", context)