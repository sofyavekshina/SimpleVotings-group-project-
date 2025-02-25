"""Модуль для создание тестовой таблицы"""

import datetime
import os
import django
import json

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "forms_site.settings")
django.setup()

from forms_app.models import *


def create_users() -> tuple[DjangoUser]:
    users: tuple[DjangoUser] = (
        DjangoUser(username="Alpha", email="alpha@mail.ru", password="qwerty"),
        DjangoUser(username="Beta", email="beta@mail.ru", password="12345"),
        DjangoUser(username="DinosavrYT", email="dino@mail.ru", password="uh9AGHS(*&G(DG))"),
        DjangoUser(username="Delta", email="delta@gmail.com", password="sdoufh9*SBASBA"),
        DjangoUser(username="Omega", email="omega@yandex.ru", password="[]asASD@")
    )
    for user in users:
        user.save(using="test")
    return users

def create_forms(users: tuple[DjangoUser]) -> tuple[FormModel]:
    forms: tuple[FormModel] = (
        FormModel(author=users[0], name="Форма 1", description="Описание 1"),
        FormModel(author=users[1], name="Форма 2", description="Описание 2"),
    )
    for form in forms:
        form.save(using="test")
    return forms

def create_questions(forms: tuple[FormModel]) -> tuple[QuestionModel]:
    options_list: list[dict[str, int]] = [
        {"lorem1": 1, "lorem2": 2, "lorem3": 3},
        {"alpha": 4, "beta": 9, "gamma": 11, "tetta": 2, "mi": 19, "ni": 39, "lambda": 28, "sigma": 19, "ro": 12, "tau": 14, "vi": 3, "hi": 0, "psi": 1, "ksi": 2, "kappa": 0, "yota": 7},
        {"epsilon": 20, "kepler": 98, "webb": 981},
        {"a1": 1, "a2": 0, "a3": 1, "a4": 10, "a5": 8, "a6": 0},
        {"b1": 9, "b2": 0, "b3": 0, "b4": 1},
        {"variant1": 10, "variant2": 20, "variant3": 30}
    ]
    questions: tuple[QuestionModel] = (
        QuestionModel(form=forms[0], text="Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod", question_type="text", is_mandatory=True, options=json.dumps(options_list[0])),
        QuestionModel(form=forms[0], text="Montes inceptos penatibus ornare quis ridiculus egestas maximus", question_type="checkbox", is_mandatory=False, options=json.dumps(options_list[1])),
        QuestionModel(form=forms[0], text="Curabitur cursus litora ligula, cras maximus donec non vel amet", question_type="radio", is_mandatory=False, options=json.dumps(options_list[2])),
        QuestionModel(form=forms[0], text="Aliquet cubilia sit, viverra per odio quis amet augue at", question_type="text", is_mandatory=True, options=json.dumps(options_list[3])),
        QuestionModel(form=forms[0], text="Hendrerit tincidunt sociosqu ex phasellus neque. Feugiat scelerisque blandit sapien;", question_type="checkbox", is_mandatory=True, options=json.dumps(options_list[4])),
        QuestionModel(form=forms[1], text="quisque adipiscing id. Neque duis facilisis maecenas mattis tempor odio", question_type="checkbox", is_mandatory=False, options=json.dumps(options_list[1])),
    )
    for question in questions:
        question.save(using="test")
    return questions

def create_answers_on_form(forms: tuple[FormModel]) -> tuple[AnswersOnFormModel]:
    answers_on_form: tuple[AnswersOnFormModel] = (
        AnswersOnFormModel(form=forms[0], answer_time=datetime.time(10, 10, 10)),
        AnswersOnFormModel(form=forms[0], answer_time=datetime.time(12, 32, 18)),
        AnswersOnFormModel(form=forms[1], answer_time=datetime.time(20, 20, 20)),
        AnswersOnFormModel(form=forms[1], answer_time=datetime.time(21, 29, 59)),
    )
    for answer_on_form in answers_on_form:
        answer_on_form.save(using="test")
    return answers_on_form

def create_answers(answers_on_form: tuple[AnswersOnFormModel], questions: tuple[QuestionModel]) -> None:
    options_list: list[dict[str, bool]] = [
        {"var1": True, "var2": True, "var3": False},
        {"var10": False, "var20": True, "var30": False},
        {"var100": True, "var200": True, "var300": True},
        {"labore": False, "exercitation": True, "enim": True}
    ]
    answers: tuple[AnswersModel] = (
        AnswersModel(answer_on_form=answers_on_form[0], question=questions[0], options=json.dumps(options_list[0])),
        AnswersModel(answer_on_form=answers_on_form[1], question=questions[0], options=json.dumps(options_list[1])),
        AnswersModel(answer_on_form=answers_on_form[2], question=questions[1], options=json.dumps(options_list[2])),
        AnswersModel(answer_on_form=answers_on_form[3], question=questions[1], options=json.dumps(options_list[3])),
    )
    for answer in answers:
        answer.save(using="test")

def create_complaints(forms: tuple[FormModel]) -> None:
    complaints: tuple[ComplaintModel] = (
        ComplaintModel(form=forms[0], text="Ущемление прав марсиан", datetime=datetime.datetime(year=2010, month=11, day=20, hour=10, minute=20, second=50)),
        ComplaintModel(form=forms[0], text="Нецензурная лексика", datetime=datetime.datetime(year=2011, month=1, day=2, hour=3, minute=14, second=20)),
        ComplaintModel(form=forms[1], text="Нарушение авторских прав", datetime=datetime.datetime(year=2020, month=9, day=29, hour=9, minute=20, second=17)),
        ComplaintModel(form=forms[1], text="Неправильно поставлены вопросы", datetime=datetime.datetime(year=2009, month=10, day=12, hour=1, minute=10, second=12)),
    )
    for complaint in complaints:
        complaint.save(using="test")

def main() -> None:
    if os.path.isfile("test_db.sqlite3"):
        print("База данных уже создана")
        return
    os.system("python manage.py migrate --database=test")
    users: tuple[DjangoUser] = create_users()
    forms: tuple[FormModel] = create_forms(users)
    questions: tuple[QuestionModel] = create_questions(forms)
    answers_on_form: tuple[AnswersOnFormModel] = create_answers_on_form(forms)
    create_answers(answers_on_form, questions)
    create_complaints(forms)

if __name__ == "__main__":
    main()
