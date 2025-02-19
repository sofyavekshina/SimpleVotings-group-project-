from django.db import models
from django.contrib.auth.models import User as DjangoUser
import uuid

class FormModel(models.Model):
    """Модель формы"""
    
    author = models.ForeignKey(DjangoUser, on_delete=models.SET_NULL, null=True)
    name: models.CharField = models.CharField(max_length=500)   
    description: models.CharField = models.CharField(max_length=1000)
    code: models.UUIDField = models.UUIDField(default=uuid.uuid4, editable=False, max_length=20, unique=True)

class QuestionModel(models.Model):
    """Модель вопроса"""
    form = models.ForeignKey(FormModel, on_delete=models.CASCADE)
    text: models.CharField = models.CharField(max_length=1000)
    question_type: models.CharField = models.CharField(max_length=50)
    is_mandatory: models.BooleanField = models.BooleanField()
    options: models.JSONField = models.JSONField()
    
class AnswersOnFormModel(models.Model):
    """Модель ответа на форму"""
    form = models.ForeignKey(FormModel, on_delete=models.CASCADE)
    answer_time: models.TimeField = models.TimeField()
    
class AnswersModel(models.Model):
    """Модель ответа"""
    answer_on_form = models.ForeignKey(AnswersOnFormModel, on_delete=models.CASCADE)
    question = models.ForeignKey(QuestionModel, on_delete=models.CASCADE)
    options: models.JSONField = models.JSONField()
