import os
import django
import json # на всякий сучай

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "forms_site.settings")
django.setup() # не уверен в этой штуке, но походу она очень важна

from forms_app.models import FormModel, QuestionModel, AnswersModel

def get_vote_data(form_id):
    """
    По идее, получает автора и название голосования по id
    """
    form = FormModel.objects.get(pk=form_id)
    return form.author, form.name

def get_voting_results(form_id):
    """
    Эта штука уже частично написана через преклонение перед Богом-Машиной, ибо мой код - нерабочая фигня
    Вернет данные словарем, на вход получает id
    """
    form = FormModel.objects.get(pk=form_id)
    vote_results = {}
    questions = QuestionModel.objects.filter(form=form)

    for question in questions:
            answers = AnswersModel.objects.filter(question=question)
            for answer in answers:
                options = answer.options  
                if isinstance(options, dict):
                    for option_name, option_value in options.items():
                        if option_value is True or option_value == "True":
                            vote_results[option_name] = vote_results.get(option_name, 0) + 1
    return vote_results

# и тут еще что-то, что будет все это сохранять в формате excel-таблицы
# потом обязательно допишу

