from django.db import models
from django.contrib.auth.models import User as DjangoUser
import uuid

class FormModel(models.Model):
    """Модель формы"""
    author = models.ForeignKey(DjangoUser, on_delete=models.SET_NULL, null=True) # Автор формы
    name: models.CharField = models.CharField(max_length=500)   # Название формы
    description: models.CharField = models.CharField(max_length=1000) # Описание формы
    code: models.UUIDField = models.UUIDField(default=uuid.uuid4, editable=False, max_length=20, unique=True) # Уникальный код формы

class QuestionModel(models.Model):
    """Модель вопроса"""
    form = models.ForeignKey(FormModel, on_delete=models.CASCADE) # Форма, к которой принадлжит вопрос
    text: models.CharField = models.CharField(max_length=1000) # Текст вопроса
    question_type: models.CharField = models.CharField(max_length=50) # Тип вопроса
    is_mandatory: models.BooleanField = models.BooleanField() # Обязательность вопроса
    options: models.JSONField = models.JSONField() # JSON вариантов ответа и количества голосов, отданных за них
    
class AnswersOnFormModel(models.Model):
    """Модель ответа на форму"""
    form = models.ForeignKey(FormModel, on_delete=models.CASCADE) # Форма, к которой принадлежит ответ на форму
    answer_time: models.TimeField = models.TimeField() # Время ответа на форму
    
class AnswersModel(models.Model):
    """Модель ответа"""
    answer_on_form = models.ForeignKey(AnswersOnFormModel, on_delete=models.CASCADE) # Ответ на форму, к которому принадлежит ответ
    question = models.ForeignKey(QuestionModel, on_delete=models.CASCADE) # Вопрос, к которому принадлежит ответ
    options: models.JSONField = models.JSONField() # JSON вопросов и значений True или False в зависимости от того, на что ответил человек
    
class ComplaintModel(models.Model):
    """Модель жалобы"""
    form = models.ForeignKey(FormModel, on_delete=models.CASCADE) # Форма, на которую написана жалоба
    text: models.TextField = models.TextField(blank=False) # Текст жалобы
    datetime: models.DateTimeField = models.DateTimeField() # Время, когда жалоба была подана

def get_form_context(code: uuid.UUID) -> dict:
    """Возвращает словарь вида {
    "name": "Название формы",
    "author": "Автор формы",
    "description": "Описание формы"
}

    :param code: uuid формы
    :type code: uuid.UUID
    :return: Словарь контекста
    :rtype: dict
    """
    
    context = {}
    form = FormModel.objects.get(code = code)

    context["name"] = form.name
    context["author"] = f"{form.author.first_name} {form.author.last_name}"
    context["description"] = form.description

    return context

def get_general_context(code: uuid.UUID) -> dict:
    """Возвращает словарь вида {
    "questions": [
        {
            "name": "Текст вопроса",
            "options": [
                {
                    "name": "Текст варианта ответа",
                    "voted": Кол-во голосов,
                    "voted_percent": Процент голосов
                },
                ...
            ]
        },
        ...
    ]
}

    :param code: uuid формы
    :type code: uuid.UUID
    :return: Словарь контекста
    :rtype: dict
    """

    context = {}
    form = FormModel.objects.get(code = code)
    questions = QuestionModel.objects.filter(form = form)
    voted_count = AnswersOnFormModel.objects.filter(form = form).count()

    context["questions"] = []
    for question in questions:
        if question.question_type == "radio" or question.question_type == "checkbox":
            context["questions"].append({"name": question.text, "options": []})
            for name, voted in question.options.items():
                if voted_count != 0:
                    voted_percent = int(round(voted / voted_count * 100))
                else:
                    voted_percent = 0
                context["questions"][-1]["options"].append({
                    "name": name,
                    "voted": voted,
                    "voted_percent": voted_percent
                    })
    
    return context

def get_separate_context(code: uuid.UUID) -> list:
    """Возвращает список вида [
    {
        "questions": [
            {
                "name": "Текст вопроса",
                "type": "Тип вопроса",
                "options": [ # Если тип вопроса radio или checkbox
                    {
                        "name": "Текст варианта ответа",
                        "voted": Проголосовали за этот вариант, или нет. Тип bool
                    },
                    ...
                ]
                "text": "Текст ответа" # Если тип вопроса text
            },
            ...
        ]
    },
    ...
]

    :param code: uuid формы
    :type code: uuid.UUID
    :return: Словарь контекста
    :rtype: list
    """

    context = []
    form = FormModel.objects.get(code = code)
    answer_forms = AnswersOnFormModel.objects.filter(form = form)

    for answer_form in answer_forms:
        answers = AnswersModel.objects.filter(answer_on_form = answer_form)
        context.append({"questions": []})
        for answer in answers:
            question = answer.question
            context[-1]["questions"].append({
                "name": question.text,
                "type": question.question_type,
            })

            if question.question_type == "radio" or question.question_type == "checkbox":
                context[-1]["questions"][-1]["options"] = []
                for name, voted in answer.options.items():
                    context[-1]["questions"][-1]["options"].append({
                        "name": name,
                        "voted": voted
                    })
            elif question.question_type == "text":
                context[-1]["questions"][-1]["text"] = answer.options["text"]
    
    return context