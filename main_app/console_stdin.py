# main_app/console_stdin.py
import queue


class ConsoleStdin:
    def __init__(self):
        self.queue = queue.Queue()
        self._closed = False

    def feed(self, text):
        if self._closed:
            return
        self.queue.put(text + "\n")

    def close(self):
        self._closed = True
        self.queue.put("")

    def readline(self, size=-1):
        return self.queue.get()

    def read(self, size=-1):
        return self.queue.get()

    def isatty(self):
        return True

    def flush(self):
        pass

    def __repr__(self):
        return "<ArrayVator ConsoleStdin>"