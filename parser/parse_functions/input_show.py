# parser/parse_functions/input_show.py
"""
Парсинг функций ввода:
    INPUT        — консольный ввод (Python input())
    INPUTSHOW    — графическое окно (Tkinter)
    INPUTSHOWFORM — форма с несколькими полями (Tkinter)

ВАЖНО:
    INPUT использует InputNode из operators/input_stmt.py
    (консольный, через Python input()).

    INPUTSHOW и INPUTSHOWFORM используют InputShowNode /
    InputShowFormNode из ast_nodes.functions.input_show
    (графические, через Tkinter).

    Не путать: это разные InputNode.
"""

from ast_nodes import InputShowNode, InputShowFormNode


# ============================================================
# INPUTSHOW — графическое окно ввода одного значения
# ============================================================
def parse_inputshow(self):
    """
    Парсинг INPUTSHOW.

    СИНТАКСИС:
        x = InputShow()
        x = InputShow("Введите число:")
        m = InputShow("Матрица:", "матрица")
    """
    self.expect('LPAREN')

    prompt = None
    mode = None

    if not self.check('RPAREN'):
        prompt = self.parse_expression()
        if self.check('COMMA'):
            self.expect('COMMA')
            mode = self.parse_expression()

    self.expect('RPAREN')
    return InputShowNode(prompt, mode)


# ============================================================
# INPUTSHOWFORM — графическая форма с несколькими полями
# ============================================================
def parse_inputshowform(self):
    """
    Парсинг INPUTSHOWFORM.

    СИНТАКСИС:
        data = InputShowForm("Анкета", "Имя", "Возраст", "Город")
    """
    self.expect('LPAREN')

    title = self.parse_expression()

    fields = []
    while self.check('COMMA'):
        self.expect('COMMA')
        if self.check('RPAREN'):
            break
        fields.append(self.parse_expression())

    self.expect('RPAREN')
    return InputShowFormNode(title, fields)


# ============================================================
# INPUT — консольный ввод
# ============================================================
def parse_input(self):
    """
    Парсинг INPUT — консольный ввод.

    СИНТАКСИС:
        a = input()
        a = input("Введите число: ")

    ПРАВИЛА:
        • Результат нужно сохранить: a = input(...).
        • Внутри — InputNode из operators/input_stmt.py
          (Python input() + автоопределение типа).
        • При EOF (Ctrl+D) или Ctrl+C возвращает None.
    """
    from operators.input_stmt import InputNode

    self.expect('LPAREN')

    prompt = None
    if not self.check('RPAREN'):
        prompt = self.parse_expression()

    self.expect('RPAREN')
    return InputNode(prompt)