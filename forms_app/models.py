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
    options: models.JSONField = models.JSONField(null=True, blank=True) # JSON вопросов и значений True или False в зависимости от того, на что ответил человек
    
class ComplaintModel(models.Model):
    """Модель жалобы"""
    form = models.ForeignKey(FormModel, on_delete=models.CASCADE) # Форма, на которую написана жалоба
    text: models.TextField = models.TextField(blank=False) # Текст жалобы
    datetime: models.DateTimeField = models.DateTimeField() # Время, когда жалоба была подана