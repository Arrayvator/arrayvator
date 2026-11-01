# parser/dispatch/input_output.py
"""
Ввод/вывод и логирование:
INPUT, INPUTLISTSHOW, INPUTINMATRIX, INPUTSHOWFORM, INPUTSHOW,
LOGTOFILE, LOGOFF, PRINT_SHOW.
"""

from ._helpers import call_parse


def dispatch(self, token_type, token, value):
    # ============================================================
    # Консольный ввод
    # ============================================================
    if token_type == 'INPUT':
        self.pos += 1
        return call_parse(self, 'parse_input')

    # ============================================================
    # Графический ввод
    # ============================================================
    if token_type == 'INPUTLISTSHOW':
        self.pos += 1
        return call_parse(self, 'parse_inputlistshow')

    if token_type == 'INPUTINMATRIX':
        self.pos += 1
        return call_parse(self, 'parse_inputinmatrix')

    if token_type == 'INPUTSHOWFORM':
        self.pos += 1
        return call_parse(self, 'parse_inputshowform')

    if token_type == 'INPUTSHOW':
        self.pos += 1
        return call_parse(self, 'parse_inputshow')

    # ============================================================
    # Логирование
    # ============================================================
    if token_type == 'LOGTOFILE':
        self.pos += 1
        return call_parse(self, 'parse_logtofile')

    if token_type == 'LOGOFF':
        self.pos += 1
        return call_parse(self, 'parse_logoff')

    # ============================================================
    # Печать в окне
    # ============================================================
    if token_type == 'PRINT_SHOW':
        self.pos += 1
        return call_parse(self, 'parse_printshow')

    return None