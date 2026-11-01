# parser/dispatch/dates.py
"""
Даты и время: DATE, DATEDIFF, AGE, DATENOW, TIMENOW, TIMESTAMP,
      YEAR, MONTH, DAY, QUARTER,
      WEEKDAY, WEEKDAYNAME, MONTHNAME,
      ADDDAYS, ADDMONTHS, ADDYEARS, DATETRUNC,
      CALENDAR, CALENDARPRO,
      HOUR, MINUTE, SECOND, AMPM, IS_PM,
      ADDHOURS, ADDMINUTES, ADDSECONDS,
      TIMETRUNC, TIME.

ВАЖНО:
    В лексере не все эти слова распознаются как ключевые токены
    (например, 'year', 'month', 'hour' приходят как IDENTIFIER).
    Поэтому в начале dispatch есть fallback: если пришёл IDENTIFIER
    со значением из списка DATE_TIME_IDENTIFIERS и следующий токен —
    LPAREN, обрабатываем как соответствующую функцию даты/времени.

    Это безопасно: 'year' и другие уже зарезервированы в
    syntax/checker.py — их нельзя использовать как имена переменных.
"""

from ._helpers import call_parse


# ============================================================
# FALLBACK: IDENTIFIER → функция даты/времени
# ============================================================
# Слова, которые лексер может отдать как IDENTIFIER,
# но которые должны обрабатываться как функции даты/времени.
# Порядок важен: более длинные имена — раньше, чтобы 'weekdayname'
# не распознавался как 'weekday'.
DATE_TIME_IDENTIFIERS = {
    'is_valid_time': 'parse_is_valid_time',
    'weekdayname':   'parse_weekdayname',
    'monthname':     'parse_monthname',
    'calendarpro':   'parse_calendarpro',
    'calendar':      'parse_calendar',
    'addseconds':    'parse_addseconds',
    'addminutes':    'parse_addminutes',
    'addhours':      'parse_addhours',
    'addyears':      'parse_addyears',
    'addmonths':     'parse_addmonths',
    'adddays':       'parse_adddays',
    'timetrunc':     'parse_timetrunc',
    'datetrunc':     'parse_datetrunc',
    'timestamp':     'parse_timestamp',
    'datediff':      'parse_datediff',
    'datenow':       'parse_datenow',
    'timenow':       'parse_timenow',
    'weekday':       'parse_weekday',
    'quarter':       'parse_quarter',
    'minute':        'parse_minute',
    'second':        'parse_second',
    'month':         'parse_month',
    'hour':          'parse_hour',
    'year':          'parse_year',
    'day':           'parse_day',
    'ampm':          'parse_ampm',
    'is_pm':         'parse_is_pm',
    'time':          'parse_time',
    'date':          'parse_date',
    'age':           'parse_age',
}


def _try_identifier_fallback(self, token_type, value):
    """
    Если пришёл IDENTIFIER со значением из DATE_TIME_IDENTIFIERS
    и следующий токен — LPAREN, обрабатываем как функцию даты/времени.

    Возвращает результат parse_* или None, если это не наш случай.
    """
    if token_type != 'IDENTIFIER':
        return None

    name = str(value).lower().strip()
    parse_func = DATE_TIME_IDENTIFIERS.get(name)
    if parse_func is None:
        return None

    # Проверяем, что следующий токен — LPAREN
    next_token = self.peek(1) if hasattr(self, 'peek') else None
    if next_token is None or next_token[0] != 'LPAREN':
        return None

    self.pos += 1
    return call_parse(self, parse_func)


def dispatch(self, token_type, token, value):
    # ============================================================
    # FALLBACK: IDENTIFIER → функция даты/времени
    # ============================================================
    result = _try_identifier_fallback(self, token_type, value)
    if result is not None:
        return result

    # ============================================================
    # КАЛЕНДАРЬ
    # ============================================================
    if token_type == 'CALENDAR':
        self.pos += 1
        return call_parse(self, 'parse_calendar')

    if token_type == 'CALENDARPRO':
        self.pos += 1
        return call_parse(self, 'parse_calendarpro')

    # ============================================================
    # СТАРЫЕ ДАТЫ
    # ============================================================
    if token_type == 'DATE':
        self.pos += 1
        return call_parse(self, 'parse_date')

    if token_type == 'DATEDIFF':
        self.pos += 1
        return call_parse(self, 'parse_datediff')

    # ============================================================
    # AGE — упрощённый DateDiff (формат всегда DD.MM.YYYY)
    # ============================================================
    if token_type == 'AGE':
        self.pos += 1
        return call_parse(self, 'parse_age')

    if token_type == 'DATENOW':
        self.pos += 1
        return call_parse(self, 'parse_datenow')

    if token_type == 'TIMENOW':
        self.pos += 1
        return call_parse(self, 'parse_timenow')

    # ============================================================
    # ИЗВЛЕЧЕНИЕ КОМПОНЕНТОВ ДАТЫ
    # ============================================================
    if token_type == 'YEAR':
        self.pos += 1
        return call_parse(self, 'parse_year')

    if token_type == 'MONTH':
        self.pos += 1
        return call_parse(self, 'parse_month')

    if token_type == 'DAY':
        self.pos += 1
        return call_parse(self, 'parse_day')

    if token_type == 'QUARTER':
        self.pos += 1
        return call_parse(self, 'parse_quarter')

    if token_type == 'WEEKDAY':
        self.pos += 1
        return call_parse(self, 'parse_weekday')

    if token_type == 'WEEKDAYNAME':
        self.pos += 1
        return call_parse(self, 'parse_weekdayname')

    if token_type == 'MONTHNAME':
        self.pos += 1
        return call_parse(self, 'parse_monthname')

    # ============================================================
    # АРИФМЕТИКА ДАТ
    # ============================================================
    if token_type == 'ADDDAYS':
        self.pos += 1
        return call_parse(self, 'parse_adddays')

    if token_type == 'ADDMONTHS':
        self.pos += 1
        return call_parse(self, 'parse_addmonths')

    if token_type == 'ADDYEARS':
        self.pos += 1
        return call_parse(self, 'parse_addyears')

    # ============================================================
    # ОБРЕЗКА ДАТ
    # ============================================================
    if token_type == 'DATETRUNC':
        self.pos += 1
        return call_parse(self, 'parse_datetrunc')

    # ============================================================
    # ВРЕМЯ — извлечение компонентов
    # ============================================================
    if token_type == 'HOUR':
        self.pos += 1
        return call_parse(self, 'parse_hour')

    if token_type == 'MINUTE':
        self.pos += 1
        return call_parse(self, 'parse_minute')

    if token_type == 'SECOND':
        self.pos += 1
        return call_parse(self, 'parse_second')

    if token_type == 'AMPM':
        self.pos += 1
        return call_parse(self, 'parse_ampm')

    if token_type == 'IS_PM':
        self.pos += 1
        return call_parse(self, 'parse_is_pm')

    # ============================================================
    # ВРЕМЯ — арифметика
    # ============================================================
    if token_type == 'ADDHOURS':
        self.pos += 1
        return call_parse(self, 'parse_addhours')

    if token_type == 'ADDMINUTES':
        self.pos += 1
        return call_parse(self, 'parse_addminutes')

    if token_type == 'ADDSECONDS':
        self.pos += 1
        return call_parse(self, 'parse_addseconds')

    # ============================================================
    # ВРЕМЯ — обрезка и конвертация
    # ============================================================
    if token_type == 'TIMETRUNC':
        self.pos += 1
        return call_parse(self, 'parse_timetrunc')

    if token_type == 'TIME':
        self.pos += 1
        return call_parse(self, 'parse_time')

    if token_type == 'TIMESTAMP':
        self.pos += 1
        return call_parse(self, 'parse_timestamp')

    return None