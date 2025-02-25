import os
import django
import openpyxl 
from django.http import HttpResponse
from django.utils.http import urlencode
import json # на всякий сучай

#=======================================================
#ВНИМАНИЕ - ДЛЯ РАБОТЫ НУЖНА ДОП. БИБЛИОТЕКА
#=======================================================

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "forms_site.settings")
django.setup()

from forms_app.models import FormModel, QuestionModel, AnswersModel

def get_voting_results(form_id):
    """
    Вернет все данные формы, и результаты словарем
    """
    form = FormModel.objects.get(code=form_id)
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
    return form.author, form.name, vote_results

def export_to_excel(request, form_id):
    """
    Экспортирует результаты голосования в excel-файл и позволяет загрузить его
    """
    author, form_name, results = get_voting_results(form_id)

    if author is None:
        return HttpResponse("Форма не найдена", status=404)

    #делаем файл
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = form_name

    #заголовки
    ws.append(["Автор", "Название голосования", "Вариант ответа", "Количество голосов"])
    author_name = author.username
    for option, count in results.items():
        ws.append([author_name, form_name, option, count])

    response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")#Не уверен
    response["Content-Disposition"] = 'attachment; ' + urlencode({"filename": f"{form_name}.xlsx"})#Не уверен
    wb.save(response)#Не уверен

    return response


