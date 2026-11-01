# ast_nodes/functions/type_handling.py
"""
Функции для работы с типами данных:
    type()         - тип значения
    is_number()    - проверка на число
    is_integer()   - проверка на целое число
    is_float()     - проверка на число с плавающей точкой
    is_string()    - проверка на строку
    is_boolean()   - проверка на логический тип
    isnone()       - проверка на None
    to_string()    - преобразование в строку
    to_number()    - преобразование в число

ВСЕ проверки is_* работают поэлементно для векторов и матриц.

type() для строк:
    • Если строка — валидная дата (без времени) → "date"
    • Если строка — валидное время                → "time"
    • Если строка — валидные дата+время           → "datetime"
    • Иначе                                       → "string"
"""

import datetime
from ..base import Node


def _is_duckdb(val):
    try:
        from duckdb_engine import DuckDBTable
        return isinstance(val, DuckDBTable)
    except ImportError:
        return False


def _apply_elementwise(val, fn, is_2d):
    from runtime.matrix import MatrExMatrix

    if isinstance(val, MatrExMatrix) and not val.is_2d:
        result = [fn(v) for v in val.data]
        return MatrExMatrix(result, False)

    if isinstance(val, MatrExMatrix) and val.is_2d:
        result = []
        for row in val.data:
            new_row = [fn(v) for v in row]
            result.append(new_row)
        return MatrExMatrix(result, True)

    return fn(val)


# ============================================================
# РАСПОЗНАВАНИЕ ДАТЫ / ВРЕМЕНИ В СТРОКЕ
# ============================================================
def _detect_datetime_kind(s):
    """
    Проверяет строку и возвращает:
        "datetime" — если это дата+время
        "date"     — если это только дата
        "time"     — если это только время
        None       — если не дата/время
    """
    if not isinstance(s, str):
        return None

    value = s.strip()
    if not value:
        return None

    # Подтягиваем автоопределение из dates_extract —
    # там уже перечислены все поддерживаемые форматы.
    try:
        from .dates_extract import (
            _DATETIME_AUTO_FORMATS,
            _DATE_AUTO_FORMATS,
            _TIME_AUTO_FORMATS,
            _to_strptime_format,
        )
    except ImportError:
        return None

    # 1. Дата + время (проверяем ПЕРВЫМ, чтобы "20.06.2025 14:30"
    #    не было принято за "date" — это datetime)
    for fmt in _DATETIME_AUTO_FORMATS:
        try:
            datetime.datetime.strptime(value, _to_strptime_format(fmt))
            return "datetime"
        except (ValueError, TypeError):
            continue

    # 2. Только дата
    for fmt in _DATE_AUTO_FORMATS:
        try:
            datetime.datetime.strptime(value, _to_strptime_format(fmt))
            return "date"
        except (ValueError, TypeError):
            continue

    # 3. Только время
    for fmt in _TIME_AUTO_FORMATS:
        try:
            datetime.datetime.strptime(value, _to_strptime_format(fmt))
            return "time"
        except (ValueError, TypeError):
            continue

    return None


# ============================================================
# TYPE
# ============================================================
class TypeNode(Node):
    def __init__(self, value):
        self.value = value

    def evaluate(self, env):
        val = self.value.evaluate(env) if hasattr(self.value, 'evaluate') else self.value

        if _is_duckdb(val):
            return "duckdb"

        if hasattr(val, 'is_2d'):
            if val.is_2d:
                return "matrix"
            else:
                return "vector"

        if val is None:
            return "null"
        elif isinstance(val, bool):
            return "boolean"
        elif isinstance(val, int):
            return "integer"
        elif isinstance(val, float):
            return "float"
        elif isinstance(val, str):
            # Проверяем: может, это дата/время в виде строки?
            kind = _detect_datetime_kind(val)
            if kind is not None:
                return kind
            return "string"
        elif isinstance(val, datetime.datetime):
            return "datetime"
        elif isinstance(val, datetime.date):
            return "date"
        elif isinstance(val, datetime.time):
            return "time"
        elif isinstance(val, list):
            return "list"
        else:
            return "unknown"

    def __repr__(self):
        return f"type({self.value})"


# ============================================================
# IS_NUMBER
# ============================================================
class IsNumberNode(Node):
    def __init__(self, value):
        self.value = value

    def evaluate(self, env):
        val = self.value.evaluate(env) if hasattr(self.value, 'evaluate') else self.value

        def fn(v):
            return isinstance(v, (int, float)) and not isinstance(v, bool)

        return _apply_elementwise(val, fn, hasattr(val, 'is_2d') and val.is_2d)

    def __repr__(self):
        return f"is_number({self.value})"


# ============================================================
# IS_INTEGER
# ============================================================
class IsIntegerNode(Node):
    def __init__(self, value):
        self.value = value

    def evaluate(self, env):
        val = self.value.evaluate(env) if hasattr(self.value, 'evaluate') else self.value

        def fn(v):
            return isinstance(v, int) and not isinstance(v, bool)

        return _apply_elementwise(val, fn, hasattr(val, 'is_2d') and val.is_2d)

    def __repr__(self):
        return f"is_integer({self.value})"


# ============================================================
# IS_FLOAT
# ============================================================
class IsFloatNode(Node):
    def __init__(self, value):
        self.value = value

    def evaluate(self, env):
        val = self.value.evaluate(env) if hasattr(self.value, 'evaluate') else self.value

        def fn(v):
            return isinstance(v, float)

        return _apply_elementwise(val, fn, hasattr(val, 'is_2d') and val.is_2d)

    def __repr__(self):
        return f"is_float({self.value})"


# ============================================================
# IS_STRING
# ============================================================
class IsStringNode(Node):
    def __init__(self, value):
        self.value = value

    def evaluate(self, env):
        val = self.value.evaluate(env) if hasattr(self.value, 'evaluate') else self.value

        def fn(v):
            return isinstance(v, str)

        return _apply_elementwise(val, fn, hasattr(val, 'is_2d') and val.is_2d)

    def __repr__(self):
        return f"is_string({self.value})"


# ============================================================
# IS_BOOLEAN
# ============================================================
class IsBooleanNode(Node):
    def __init__(self, value):
        self.value = value

    def evaluate(self, env):
        val = self.value.evaluate(env) if hasattr(self.value, 'evaluate') else self.value

        def fn(v):
            return isinstance(v, bool)

        return _apply_elementwise(val, fn, hasattr(val, 'is_2d') and val.is_2d)

    def __repr__(self):
        return f"is_boolean({self.value})"


# ============================================================
# ISNONE
# ============================================================
class IsNullNode(Node):
    """Проверка на None. Поэлементно."""
    def __init__(self, value):
        self.value = value

    def evaluate(self, env):
        val = self.value.evaluate(env) if hasattr(self.value, 'evaluate') else self.value

        def fn(v):
            return v is None

        return _apply_elementwise(val, fn, hasattr(val, 'is_2d') and val.is_2d)

    def __repr__(self):
        return f"isnone({self.value})"


# ============================================================
# TO_STRING
# ============================================================
class ToStringNode(Node):
    """Преобразование в строку. Поэлементно."""
    def __init__(self, value):
        self.value = value

    def evaluate(self, env):
        val = self.value.evaluate(env) if hasattr(self.value, 'evaluate') else self.value

        def fn(v):
            if v is None:
                return ""
            if _is_duckdb(v):
                return str(v)
            return str(v)

        return _apply_elementwise(val, fn, hasattr(val, 'is_2d') and val.is_2d)

    def __repr__(self):
        return f"to_string({self.value})"


# ============================================================
# TO_NUMBER
# ============================================================
class ToNumberNode(Node):
    """Преобразование в число. Поэлементно."""
    def __init__(self, value):
        self.value = value

    def evaluate(self, env):
        val = self.value.evaluate(env) if hasattr(self.value, 'evaluate') else self.value

        def fn(v):
            if v is None:
                return None
            if _is_duckdb(v):
                return None
            try:
                if isinstance(v, str):
                    s = v.strip()
                    if s == "":
                        return None
                    if '.' in s:
                        return float(s)
                    else:
                        return int(s)
                return v
            except (ValueError, TypeError):
                return None

        return _apply_elementwise(val, fn, hasattr(val, 'is_2d') and val.is_2d)

    def __repr__(self):
        return f"to_number({self.value})"