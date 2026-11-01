# editor/console_stdin.py
"""
Замена sys.stdin для консоли ArrayVator.
"""

import sys
import queue


class ConsoleStdin:
    def __init__(self):
        self.queue = queue.Queue()

    def feed(self, text):
        """Кладёт строку в очередь (вызывает ConsoleWindow по Enter)."""
        self.queue.put(text + "\n")

    def readline(self, size=-1):
        return self.queue.get()

    def read(self, size=-1):
        return self.queue.get()

    def isatty(self):
        return True

    def flush(self):
        pass

    def close(self):
        pass

    def __repr__(self):
        return "<ArrayVator ConsoleStdin>"


def install():
    """Подменить sys.stdin. Вернуть объект для связи с Entry."""
    stdin = ConsoleStdin()
    sys.stdin = stdin
    return stdin