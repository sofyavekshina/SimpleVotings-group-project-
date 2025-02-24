import abc
import copy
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
    "id": id формы,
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

    context["id"] = form.id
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
                    voted_percent = f"{(voted / voted_count * 100):.2f}"
                else:
                    voted_percent = 0
                context["questions"][-1]["options"].append({
                    "name": name,
                    "voted": voted,
                    "voted_percent": voted_percent
                    })
    
    return context

def get_answer_context(id: int) -> dict:
    """Возвращает словарь вида {
    "id": id ответа,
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
}

    :param id: id ответа
    :type id: int
    :return: Словарь контекста
    :rtype: dict
    """

    context = {
        "id": id,
        "questions": [],
    }
    answer_form = AnswersOnFormModel.objects.get(id = id)

    answers = AnswersModel.objects.filter(answer_on_form = answer_form)
    for answer in answers:
        question = answer.question
        context["questions"].append({
            "name": question.text,
            "type": question.question_type,
        })

        if question.question_type == "radio" or question.question_type == "checkbox":
            context["questions"][-1]["options"] = []
            for name, voted in answer.options.items():
                context["questions"][-1]["options"].append({
                    "name": name,
                    "voted": voted
                })
        elif question.question_type == "text":
            context["questions"][-1]["text"] = answer.options["text"]
    
    return context

class BooleanOperator(abc.ABC):
    @staticmethod
    @abc.abstractmethod
    def execute() -> bool:
        pass

class NotOperator(BooleanOperator):
    @staticmethod
    def execute(x: bool) -> bool:
        return not bool(x)

class EqualOperator(BooleanOperator):
    @staticmethod
    def execute(x: bool | int, y: bool | int) -> bool:
        return x == y

class XorOperator(BooleanOperator):
    @staticmethod
    def execute(x: bool | int, y: bool | int) -> bool:
        return x != y

class AndOperator(BooleanOperator):
    @staticmethod
    def execute(x: bool, y: bool) -> bool:
        return bool(x) and bool(y)

class OrOperator(BooleanOperator):
    @staticmethod
    def execute(x: bool, y: bool) -> bool:
        return bool(x) or bool(y)

def calculate_condition(condition: list[str | bool | int | list]) -> bool:
    """Вычисляет данное логическое выражение

    :param condition: Список из логических операторов "!", "==", "!=", "&", "|", занчений типа bool и типа int
    :type condition: list[str | bool | int | list]
    :return: Результат логического выражения
    :rtype: bool
    """
    condition = copy.deepcopy(condition)

    operators = {
        "!": NotOperator,
        "==": EqualOperator,
        "!=": XorOperator,
        "&": AndOperator,
        "|": OrOperator,
    }
    levels = {
        "!": 0,
        "==": 1,
        "!=": 1,
        "&": 2,
        "|": 3,
    }
    max_level = 4

    for i in range(len(condition)):
        if type(condition[i]) is list:
            condition[i] = calculate_condition(condition[i])
    
    for level in range(max_level):
        i = 0
        while i < len(condition) - 1:
            if levels.get(condition[i], max_level) == level:
                if operators[condition[i]] is NotOperator:
                    condition[i + 1] = operators[condition[i]].execute(condition[i + 1])
                    condition.pop(i)
                    i += 1
                else:
                    condition[i - 1] = operators[condition[i]].execute(condition[i - 1], condition[i + 1])
                    condition.pop(i)
                    condition.pop(i)
            else:
                i += 1
    
    return condition[0]

def substitute_parameters(condition: list[str | bool | int | list], context: dict) -> list[str | bool | int | list]:
    """Заменяет параметры в логическом выражении на значения в указанном словаре контекста ответа на форму

    :param condition: Логическое выражение
    :type condition: list[str  |  bool  |  int  |  list]
    :param context: Словарь контекста ответа на форму
    :type context: dict
    :return: Преобразованное логическое выражение
    :rtype: list[str | bool | int | list]
    """
    condition = copy.deepcopy(condition)

    operators = [
        "!",
        "==",
        "!=",
        "&",
        "|",
    ]
    
    for i in range(len(condition)):
        if type(condition[i]) is list:
            condition[i] = substitute_parameters(condition[i], context)
    
    i = 0
    while i < len(condition):
        if type(condition[i]) is str and operators.count(condition[i]) == 0:
            keys = condition[i].split(".")
            value = copy.deepcopy(context)
            for key in keys:
                try: key = int(key) - 1
                except ValueError: pass
                try:
                    if type(key) is int and (key < 0 or key >= len(value)):
                        raise ValueError("Некорректный параметр")
                    value = value[key]
                except KeyError:
                    raise ValueError("Некорректный параметр")
            if not type(value) is int and not type(value) is bool and not type(value) is str:
                raise ValueError("Некорректный параметр")
            condition[i] = value
        i += 1
    print(condition)
    return condition

def get_separate_context(code: uuid.UUID, condition: list[str | bool | int | list]) -> list:
    """Возвращает список вида [
    {
        "id": id ответа,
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
    :param condition: Условие с параметрами, по которому нужно искать ответы
    :type condition: list[str | bool | int | list]
    :return: Словарь контекста
    :rtype: list
    """
    condition = copy.deepcopy(condition)

    context = []
    form = FormModel.objects.get(code = code)
    answer_forms = AnswersOnFormModel.objects.filter(form = form)

    for answer_form in answer_forms:
        answer_context = get_answer_context(answer_form.id)
        if calculate_condition(substitute_parameters(condition, answer_context)) == True:
            context.append(answer_context)
    
    return context

def parse_condition_brakets(condition: list[str | bool | int]) -> list[str | bool | int | list]:
    """Перобразует логическое выражение из str и bool во вложенный список

    :param condition: Логическое выражение
    :type condition: list[str | bool | int]
    :return: Перобразованное логическое выражение
    :rtype: list[str | bool | int | list]
    """
    condition = copy.deepcopy(condition)
    
    while condition.count("(") > 0:
        braket_index = condition.index("(")
        queue = 1
        i = braket_index
        while queue > 0:
            i += 1
            if condition[i] == "(":
                queue += 1
            elif condition[i] == ")":
                queue -= 1
        condition[braket_index] = condition[braket_index + 1:i]
        while i != braket_index:
            condition.pop(braket_index + 1)
            i -= 1
        condition[braket_index] = parse_condition_brakets(condition[braket_index])
    
    return condition

def parse_condition(condition: str) -> list[str | bool | int | list]:
    """Преобразует логическое выражение

    :param condition: Логическое выражение состоящее из операторов вида "!", "==", "!=", "&", "|", "not", "and", "or", "xor" и значений вида "0", "1", "false", "true". Вместо значений могут быть строковые параметры
    :type condition: str
    :return: Список логических операций, значений и параметров
    :rtype: list[str | bool | int | list]
    """
    if len(condition) < 1:
        raise ValueError("Введите условие")

    condition = copy.deepcopy(condition)

    parse = {
        "0": False,
        "1": True,
        "false": False,
        "true": True,
        "!": "!",
        "==": "==",
        "!=": "!=",
        "&": "&",
        "|": "|",
        "not": "!",
        "and": "&",
        "or": "|",
        "xor": "!=",
        "(": "(",
        ")": ")",
    }
    types = [
        ["==", "!=", "&", "|", ")"],
        [True, False, "keyword", "!", "("],
        [True, False, "keyword", "("],
        [True, False, "keyword", ")"],
    ]
    order = {
        False: 0,
        True: 0,
        "(": 1,
        ")": 0,
        "!": 2,
        "==": 1,
        "!=": 1,
        "&": 1,
        "|": 1,
        "keyword": 0,
    }
    operators = [
        "(",
        ")",
        "!=",
        "==",
        "!",
        "&",
        "|",
    ]
    queue = []
    
    condition = condition.lower().split()

    i = 0
    while i < len(condition):
        for operator in operators:
            operator_index = condition[i].find(operator)
            if len(condition[i]) > len(operator) and not (operator == "!" and condition[i] == "!=") and operator_index != -1:
                if operator_index == 0:
                    condition[i] = condition[i][len(operator):]
                    condition.insert(i, operator)
                else:
                    condition.insert(i + 1, condition[i][operator_index:])
                    condition[i] = condition[i][:operator_index]
                operator_index = condition[i].find(operator)
        i += 1

    i = 0
    while i < len(condition):
        condition[i] = parse.get(condition[i], condition[i])
        i += 1
    
    first = parse.get(condition[0], "keyword")
    last = parse.get(condition[-1], "keyword")
    if types[1].count(first) == 0 or types[3].count(last) == 0:
        raise ValueError("Некорректное условие")
    i = 0
    while i < len(condition) - 1:
        first = parse.get(condition[i], "keyword")
        second = parse.get(condition[i + 1], "keyword")
        if types[order[first]].count(second) == 0:
            raise ValueError("Некорректное условие")
        i += 1
    
    i = 0
    while i < len(condition):
        if type(condition[i]) is str:
            try:
                condition[i] = int(condition[i])
            except ValueError:
                if (condition[i].count("\"") == 2 and condition[i].count("'") == 0 and condition[i][0] == "\"" and condition[i][-1] == "\"") \
                or (condition[i].count("\"") == 0 and condition[i].count("'") == 2 and condition[i][0] == "'" and condition[i][-1] == "'"):
                    condition[i] = condition[i][1:len(condition[i]) - 1]
                elif condition[i].count("\"") + condition[i].count("'") > 0:
                    raise ValueError("Некорректный параметр")
        i += 1
    
    for element in condition:
        if element == "(":
            queue.append(element)
        elif element == ")" and len(queue) > 0 and queue[-1] == "(":
            queue.pop()
        elif element == ")":
            raise ValueError("Некорректное условие")
    if len(queue) > 0:
        raise ValueError("Некорректное условие")
    
    condition = parse_condition_brakets(condition)
    
    return condition