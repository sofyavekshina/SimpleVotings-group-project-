import sqlite3
import random, string
from os.path import isfile

def create_users_db(connection: sqlite3.Connection, cursor: sqlite3.Cursor) -> None:
    create_users_db: str = """CREATE TABLE forms_app_usermodel (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    login TEXT,
                    password TEXT,
                    email TEXT
                );"""
    cursor.execute(create_users_db)
    
    letters = string.ascii_letters
    names: list[str] = ["\"John\"", "\"Alpha\"", "\"StalkerSniper2000\"", "\"LutiyOpros\"", "\"QWERTY\""]
    emails: list[str] = ["\"john@mail.ru\"", "\"alpha@gmail.com\"", "\"stalkersniper2000@mail.ru\"", "\"lutiyopros@gmail.com\"", "\"qwerty@gmail.com\""]
    queryes: list[str] = []
    for i in range(5):
        password: str = "\"" + "".join(random.choice(letters) for i in range(10)) + "\""
        query: str = "({}, {}, {})".format(names[i], password, emails[i])
        queryes.append(query)
    cursor.execute("INSERT INTO forms_app_usermodel(login, password, email) VALUES {}".format(", ".join(queryes)))
    connection.commit()

def create_form_db(connection: sqlite3.Connection, cursor: sqlite3.Cursor) -> None:
    create_forms_db: str = """CREATE TABLE forms_app_formmodel (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                author TEXT,
                                name TEXT, 
                                description TEXT,
                                code TEXT,
                                FOREIGN KEY (author)  REFERENCES forms_app_usermodel (login)
                            );"""
    cursor.execute(create_forms_db)
    name1: str = "\"Опрос по столам\""
    description1: str = "\"Проголосуйте за правильный стол на все случаи жизни\""
    code1: str = "\"" + "".join([str(random.randint(0, 9)) for i in range(20)]) + "\""
    cursor.execute("SELECT login FROM forms_app_usermodel WHERE id = 1")
    user1: str = "\"" + str(cursor.fetchone()[0]) + "\""
    
    name2: str = "\"Опрос по стульям\""
    description2: str = "\"Проголосуйте за правильный стул на все случаи жизни\""
    code2: str = "\"" + "".join([str(random.randint(0, 9)) for i in range(20)]) + "\""
    cursor.execute("SELECT login FROM forms_app_usermodel WHERE id = 2")
    user2: str = "\"" + str(cursor.fetchone()[0]) + "\""
    
    name3: str = "\"Опрос по бравл старсу\""
    description3: str = "\"Кто ваш любимый боец в бравл старс?\""
    code3: str = "\"" + "".join([str(random.randint(0, 9)) for i in range(20)]) + "\""
    cursor.execute("SELECT login FROM forms_app_usermodel WHERE id = 3")
    user3: str = "\"" + str(cursor.fetchone()[0]) + "\""
    
    cursor.execute("INSERT INTO forms_app_formmodel(author, name, description, code) VALUES ({}, {}, {}, {}), ({}, {}, {}, {}), ({}, {}, {}, {})".format(user1, name1, description1, code1, user2, name2, description2, code2, user3, name3, description3, code3))
    connection.commit()

with sqlite3.connect("SQLite/../test.db") as connection:
    cursor: sqlite3.Cursor = connection.cursor()

    # Пользователи
    create_users_db(connection, cursor)
    create_form_db(connection, cursor)