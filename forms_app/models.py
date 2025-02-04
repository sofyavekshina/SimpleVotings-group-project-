from django.db import models
import random
class UserModel(models.Model):
    """Модель пользователя"""
    login: models.CharField = models.CharField(max_length=100)
    password: models.CharField = models.CharField(max_length=100)
    email: models.EmailField = models.EmailField(max_length=100)
    
class FormModel(models.Model):
    """Модель формы"""
    author = models.ForeignKey(UserModel, on_delete=models.SET_NULL, null=True)
    name: models.CharField = models.CharField(max_length=500)
    description: models.CharField = models.CharField(max_length=1000)
    code: models.CharField = models.CharField(max_length=20, default="".join([str(random.randint(0, 9)) for i in range(20)]))
    
class QuestionModel(models.Model):
    """Модель вопроса"""
    form = models.ForeignKey(FormModel, on_delete=models.CASCADE)
    text: models.CharField = models.CharField(max_length=1000)
    question_type: models.CharField = models.CharField(max_length=50)
    isMandatory: models.BooleanField = models.BooleanField()
    options: models.JSONField = models.JSONField()
    
class AnswersModel(models.Model):
    """Модель ответа"""
    text: models.CharField = models.CharField(max_length=1000)
    question = models.ForeignKey(QuestionModel, on_delete=models.CASCADE)
    options: models.JSONField = models.JSONField()
    
class AnswersOnFormModel(models.Model):
    """Модель ответа на форму"""
    form = models.ForeignKey(FormModel, on_delete=models.CASCADE)
    answer_time: models.TimeField = models.TimeField()