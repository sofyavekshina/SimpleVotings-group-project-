from django.db import models
from django.contrib.auth.models import User as DjangoUser
import random

def generate_unique_code_for_formmodel() -> str:
    code: str = "".join([str(random.randint(0, 9)) for i in range(20)])
    for formmodel in FormModel.objects.all():
        if code == formmodel.code:
            return generate_unique_code_for_formmodel()
    return code

UserModel = DjangoUser

class FormModel(models.Model):
    """Модель формы"""
    author = models.ForeignKey(UserModel, on_delete=models.SET_NULL, null=True)
    name: models.CharField = models.CharField(max_length=500)
    description: models.CharField = models.CharField(max_length=1000)
    code: models.CharField = models.CharField(max_length=20, default=generate_unique_code_for_formmodel())
    
    
class QuestionModel(models.Model):
    """Модель вопроса"""
    form = models.ForeignKey(FormModel, on_delete=models.CASCADE)
    text: models.CharField = models.CharField(max_length=1000)
    question_type: models.CharField = models.CharField(max_length=50)
    is_mandatory: models.BooleanField = models.BooleanField()
    options: models.JSONField = models.JSONField()
    
    
class AnswersModel(models.Model):
    """Модель ответа"""
    question = models.ForeignKey(QuestionModel, on_delete=models.CASCADE)
    options: models.JSONField = models.JSONField()
    
    
class AnswersOnFormModel(models.Model):
    """Модель ответа на форму"""
    form = models.ForeignKey(FormModel, on_delete=models.CASCADE)
    answer_time: models.TimeField = models.TimeField()
