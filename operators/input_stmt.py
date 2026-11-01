# operators/input_stmt.py
"""
Консольный ввод через sys.stdin.

СИНТАКСИС:
    a = input()
    a = input("Введите число: ")

Использует стандартный Python input(). sys.stdin подменяется
редактором на ConsoleStdin (очередь, привязанная к Entry в консоли).
"""

from ast_nodes import Node


class InputNode(Node):
    """
    Консольный ввод через стандартный input().

    ПРАВИЛА:
        • Автоопределение типа: int / float / bool / None / str.
        • Пустая строка → "".
        • "true"/"false" → True/False.
        • "none"/"null" → None.
        • При EOF (Ctrl+D) → None.
        • При Ctrl+C → None.
    """

    def __init__(self, prompt=None):
        self.prompt = prompt

    def _auto_convert(self, text):
        if text is None:
            return None

        stripped = text.strip()

        if stripped == "":
            return ""

        lower = stripped.lower()

        if lower in ("none", "null"):
            return None

        if lower == "true":
            return True
        if lower == "false":
            return False

        try:
            if "." not in stripped and "e" not in lower:
                return int(stripped)
        except (ValueError, AttributeError):
            pass

        try:
            if "." in stripped or "e" in lower:
                return float(stripped)
        except (ValueError, AttributeError):
            pass

        return text

    def evaluate(self, env):
        prompt_text = ""
        if self.prompt is not None:
            prompt_val = (
                self.prompt.evaluate(env)
                if hasattr(self.prompt, "evaluate")
                else self.prompt
            )
            prompt_text = "" if prompt_val is None else str(prompt_val)

        if prompt_text:
            print(prompt_text, end="", flush=True)

        try:
            raw = input()
        except EOFError:
            return None
        except KeyboardInterrupt:
            return None

        return self._auto_convert(raw)

    def execute(self, env):
        return self.evaluate(env)

    def __repr__(self):
        if self.prompt is None:
            return "input()"
        return f"input({self.prompt})"


def parse_input(self):
    self.expect('LPAREN')

    prompt = None
    if not self.check('RPAREN'):
        prompt = self.parse_expression()

    self.expect('RPAREN')
    return InputNode(prompt)