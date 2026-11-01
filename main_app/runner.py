# main_app/runner.py
"""
Запуск кода ArrayVator.

Выполнение — в отдельном потоке, чтобы:
    • mainloop Tkinter не блокировался на input();
    • ввод в консоль работал, пока скрипт ждёт;
    • «Стоп» и закрытие окон работали всегда.
"""

import os
import sys
import threading
import traceback
import tkinter as tk
from tkinter import messagebox

from locales import t
from lexer import Lexer
from parser import Parser
from errors import ArrayVatorError, format_error

from .console_stdin import ConsoleStdin


_is_running = False
_open_windows = set()


def register_window(window):
    if window is None:
        return
    try:
        _open_windows.add(window)

        def _on_destroy(event):
            if event.widget is window:
                _open_windows.discard(window)

        window.bind("<Destroy>", _on_destroy, add="+")
    except Exception:
        pass


def close_all_windows():
    for w in list(_open_windows):
        try:
            if w.winfo_exists():
                w.destroy()
        except Exception:
            pass
    _open_windows.clear()


def stop_program(app):
    global _is_running
    close_all_windows()
    _is_running = False

    # Разбудить input(), если он ждёт
    try:
        if app.console.stdin is not None:
            app.console.stdin.close()
    except Exception:
        pass

    try:
        app.console.write("\n" + "=" * 60 + "\n")
        app.console.write("⏹ Выполнение остановлено.\n")
        app.console.write("=" * 60 + "\n\n")
        app.status_label.config(text="Остановлено")
    except Exception:
        pass


class _ConsoleRedirector:
    """Пишет в консоль редактора. Из фонового потока — через root.after."""

    def __init__(self, app, console):
        self.app = app
        self.console = console

    def write(self, text):
        if not text:
            return
        try:
            if threading.current_thread() is threading.main_thread():
                self.console.write(text)
            else:
                self.app.root.after(0, lambda t=text: self.console.write(t))
        except Exception:
            pass

    def flush(self):
        pass


def run_code(app):
    global _is_running

    if _is_running:
        ans = messagebox.askyesno(
            t("dlg_warning"),
            "Программа уже выполняется.\n\n"
            "Закрыть все открытые окна и запустить заново?"
            if t("app_title").startswith("ArrayVator Р")
            else
            "Program is already running.\n\n"
            "Close all open windows and run again?"
        )
        if not ans:
            return
        close_all_windows()
        _is_running = False

    code = app.editor.get(1.0, tk.END)
    if not code.strip():
        messagebox.showwarning(t("dlg_warning"), t("dlg_no_code"))
        return

    # 1. Показать консоль (создаст text_widget, если ещё нет)
    app.console.show()

    _is_running = True
    close_all_windows()

    app.console.write("\n" + "=" * 60 + "\n")
    app.console.write(t("run_start") + "\n")
    app.console.write("=" * 60 + "\n")
    app.console.write(f"{t('console_workdir')}: {os.getcwd()}\n\n")
    app.status_label.config(text=t("status_running"))

    old_stdin = sys.stdin
    old_stdout = sys.stdout
    old_stderr = sys.stderr

    sys.stdout = _ConsoleRedirector(app, app.console)
    sys.stderr = _ConsoleRedirector(app, app.console)

    # 2. stdin: очередь + feed() из ConsoleWindow
    stdin_redirect = ConsoleStdin()
    app.console.stdin = stdin_redirect
    sys.stdin = stdin_redirect

    # 3. Фоновый поток
    def worker():
        global _is_running
        try:
            try:
                from syntax import (check_all_lines, find_hint,
                                    get_function_hint)
                syntax_available = True
            except ImportError:
                syntax_available = False

            if syntax_available:
                syntax_error = check_all_lines(code)
                if syntax_error:
                    raise syntax_error

            lexer = Lexer(code)
            tokens = lexer.tokenize()
            parser = Parser(tokens, source=code)
            parser.parse_program()

            app.root.after(0, lambda: _on_success(app))

        except ArrayVatorError as e:
            app.root.after(0, lambda e=e: _on_error(app, e, syntax_available))
        except Exception as e:
            app.root.after(0, lambda e=e: _on_unexpected(app, e))
        finally:
            def _restore():
                global _is_running
                sys.stdin = old_stdin
                sys.stdout = old_stdout
                sys.stderr = old_stderr
                if app.console.stdin is stdin_redirect:
                    app.console.stdin = None
                _is_running = False
            try:
                app.root.after(0, _restore)
            except Exception:
                pass

    threading.Thread(target=worker, daemon=True).start()


def _on_success(app):
    try:
        app.console.write("\n" + "=" * 60 + "\n")
        app.console.write(t("run_done") + "\n")
        app.console.write("=" * 60 + "\n\n")
        app.status_label.config(text=t("status_ok"))
    except Exception:
        pass


def _on_error(app, e, syntax_available):
    try:
        app.console.write("\n")
        app.console.write(format_error(e))

        if syntax_available:
            source_line = e.context.source_line if e.context else None
            hint_shown = False

            if source_line:
                line_hint = find_hint(source_line)
                if line_hint:
                    app.console.write("\n")
                    app.console.write_hint(f"💡 {line_hint['reason']}\n")
                    app.console.write_hint(line_hint['suggestion'] + "\n")
                    hint_shown = True

            if not hint_shown and source_line:
                func_hint = get_function_hint(source_line)
                if func_hint:
                    app.console.write("\n")
                    app.console.write_hint(func_hint["text"] + "\n")

        app.status_label.config(text=t("status_error"))
    except Exception:
        pass


def _on_unexpected(app, e):
    try:
        app.console.write("\n" + "=" * 60 + "\n")
        app.console.write(t("run_unexpected") + "\n")
        app.console.write("=" * 60 + "\n")
        app.console.write(str(e) + "\n\n")
        app.console.write(traceback.format_exc() + "\n")
        app.console.write("=" * 60 + "\n\n")
        app.status_label.config(text=t("status_error"))
    except Exception:
        pass