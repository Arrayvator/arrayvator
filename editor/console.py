# editor/console.py
"""
Окно консоли ArrayVator Editor.

Ввод — прямо в ScrolledText (как в терминале):
    • Пока runner.run_code() не запустил скрипт — ввод отключён
      (клавиши идут как обычно, ничего не блокируется).
    • Когда скрипт запущен — есть self.stdin (ConsoleStdin).
      Всё, что напечатано после последнего Enter, копится в буфере.
      Enter → self.stdin.feed(буфер) → фоновый input() просыпается.
      Backspace → удаляет последний символ буфера.

Вывод:
    • write()/write_error()/write_hint() — вызываются из главного
      потока (runner.run_code оборачивает их через root.after).
"""

import os
import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox

from locales import t
from theme import make_button


class ConsoleWindow:
    def __init__(self, root, theme):
        self.root = root
        self.theme = theme

        self.window = None
        self.text_widget = None

        # Буфер текущей строки ввода
        self._input_buffer = ""

        # Сюда runner.run_code() положит ConsoleStdin (с feed()).
        # Пока None — ввод отключён.
        self.stdin = None

    # ============================================================
    # СОЗДАНИЕ
    # ============================================================
    def create(self):
        T = self.theme

        if self.window is not None and self.window.winfo_exists():
            return

        self.window = tk.Toplevel(self.root)
        self.window.title(t("console_title"))
        self.window.geometry("900x600")
        self.window.configure(bg=T['bg'])
        self.window.protocol("WM_DELETE_WINDOW", self.hide)

        # ------------------------------------------------------------
        # Заголовок
        # ------------------------------------------------------------
        header = tk.Frame(self.window, bg=T['bg_alt'], height=40)
        header.pack(fill=tk.X)
        header.pack_propagate(False)

        tk.Label(
            header, text="📟 " + t("console_title"),
            bg=T['bg_alt'], fg=T['text'],
            font=("Segoe UI", 11, "bold"),
        ).pack(side=tk.LEFT, padx=14, pady=10)

        # ------------------------------------------------------------
        # ScrolledText — и вывод, и ввод
        # ------------------------------------------------------------
        text_frame = tk.Frame(self.window, bg=T['bg'])
        text_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=(8, 4))

        self.text_widget = scrolledtext.ScrolledText(
            text_frame, wrap=tk.WORD, font=("Consolas", 11),
            bg=T['console_bg'], fg=T['console_fg'],
            insertbackground=T['console_fg'],
            relief="flat", bd=0,
            highlightthickness=1,
            highlightbackground=T['border'],
            undo=False,
        )
        self.text_widget.pack(expand=True, fill=tk.BOTH)

        self.text_widget.tag_config("error",   foreground=T['console_err'])
        self.text_widget.tag_config("warning", foreground=T['console_warn'])
        self.text_widget.tag_config("success", foreground=T['console_ok'])
        self.text_widget.tag_config("info",    foreground=T['console_info'])
        self.text_widget.tag_config("dim",     foreground=T['console_dim'])
        self.text_widget.tag_config("hint",    foreground=T['console_hint'],
                                    font=("Consolas", 11, "italic"))

        # ============================================================
        # ПЕРЕХВАТ ВВОДА
        # ============================================================
        self.text_widget.bind("<Key>", self._on_key, add="+")
        self.text_widget.bind("<Return>", self._on_return, add="+")
        self.text_widget.bind("<BackSpace>", self._on_backspace, add="+")
        self.text_widget.bind("<Control-v>", self._on_paste, add="+")
        self.text_widget.bind("<Control-V>", self._on_paste, add="+")

        # ------------------------------------------------------------
        # Кнопки
        # ------------------------------------------------------------
        btn_frame = tk.Frame(self.window, bg=T['bg'])
        btn_frame.pack(pady=(0, 12))

        make_button(btn_frame, "🗑  " + t("console_clear"),
                    self.clear, T, variant='ghost').pack(side=tk.LEFT, padx=6)
        make_button(btn_frame, "📋  " + t("console_copy"),
                    self.copy_all, T, variant='ghost').pack(side=tk.LEFT, padx=6)
        make_button(btn_frame, "💾  " + t("console_save"),
                    self.save_to_file, T, variant='ghost').pack(side=tk.LEFT, padx=6)
        make_button(btn_frame, "✕  " + t("console_close"),
                    self.hide, T, variant='danger').pack(side=tk.LEFT, padx=6)

        # ------------------------------------------------------------
        # Приветствие
        # ------------------------------------------------------------
        self.write("=" * 60 + "\n")
        self.write(t("console_title") + "\n")
        self.write("=" * 60 + "\n\n")
        self.write(f"{t('console_workdir')}: {os.getcwd()}\n")
        self.write("=" * 60 + "\n\n")

    # ============================================================
    # ВВОД — ПЕРЕХВАТ КЛАВИШ
    # ============================================================
    def _input_active(self):
        """Ввод активен только когда runner запустил скрипт."""
        return self.stdin is not None

    def _on_key(self, event):
        """
        Перехват обычных клавиш.
        Если ввод НЕ активен — пропускаем всё как есть (Tk обработает).
        Если активен — набираем в буфер.
        """
        if not self._input_active():
            return None

        # Спец-клавиши не трогаем — они обрабатываются отдельно
        if event.keysym in (
            'Return', 'BackSpace', 'Tab', 'Escape',
            'Left', 'Right', 'Up', 'Down',
            'Home', 'End', 'Prior', 'Next',
            'Shift_L', 'Shift_R', 'Control_L', 'Control_R',
            'Alt_L', 'Alt_R', 'Caps_Lock',
            'F1', 'F2', 'F3', 'F4', 'F5', 'F6',
            'F7', 'F8', 'F9', 'F10', 'F11', 'F12',
        ):
            return None

        # Ctrl+... не перехватываем (Ctrl+C копирует и т.п.)
        if event.state & 0x4:  # Control
            return None

        # Печатный символ — event.char непустой
        ch = event.char
        if ch and ch.isprintable():
            self._input_buffer += ch
            self.text_widget.insert(tk.END, ch)
            self.text_widget.see(tk.END)
            return "break"

        return None

    def _on_return(self, event=None):
        """Enter → отдать строку в ConsoleStdin."""
        if not self._input_active():
            return None

        text = self._input_buffer
        self._input_buffer = ""

        # Переводим строку визуально
        self.text_widget.insert(tk.END, "\n")
        self.text_widget.see(tk.END)

        try:
            self.stdin.feed(text)
        except Exception:
            pass

        return "break"

    def _on_backspace(self, event=None):
        """Backspace — удалить последний символ буфера."""
        if not self._input_active():
            return None

        if not self._input_buffer:
            return "break"

        self._input_buffer = self._input_buffer[:-1]

        # Удаляем последний символ из виджета (если он последний)
        try:
            end = self.text_widget.index("end-1c")
            # Проверяем, что последний символ — не '\n'
            last = self.text_widget.get(f"{end}-1c", end)
            if last and last != "\n":
                self.text_widget.delete(f"{end}-1c", end)
        except Exception:
            pass

        return "break"

    def _on_paste(self, event=None):
        """Ctrl+V — вставить из буфера обмена в строку ввода."""
        if not self._input_active():
            return None

        try:
            text = self.root.clipboard_get()
        except Exception:
            return "break"

        # Убираем переводы строк из многострочной вставки
        text = text.replace("\r", "").replace("\n", " ")

        if not text:
            return "break"

        self._input_buffer += text
        self.text_widget.insert(tk.END, text)
        self.text_widget.see(tk.END)

        return "break"

    # ============================================================
    # ВЫВОД
    # ============================================================
    def write(self, text):
        try:
            if self.text_widget and self.text_widget.winfo_exists():
                self.text_widget.insert(tk.END, text)
                self.text_widget.see(tk.END)
                self.text_widget.update_idletasks()
        except Exception:
            pass

    def write_error(self, text):
        try:
            if self.text_widget and self.text_widget.winfo_exists():
                self.text_widget.insert(tk.END, text, "error")
                self.text_widget.see(tk.END)
        except Exception:
            pass

    def write_hint(self, text):
        try:
            if self.text_widget and self.text_widget.winfo_exists():
                self.text_widget.insert(tk.END, text, "hint")
                self.text_widget.see(tk.END)
        except Exception:
            pass

    # ============================================================
    # КНОПКИ
    # ============================================================
    def clear(self):
        try:
            if self.text_widget and self.text_widget.winfo_exists():
                self.text_widget.delete(1.0, tk.END)
            self._input_buffer = ""
        except Exception:
            pass

    def copy_all(self):
        try:
            if not self.text_widget or not self.text_widget.winfo_exists():
                return
            content = self.text_widget.get("1.0", tk.END)
            self.root.clipboard_clear()
            self.root.clipboard_append(content)
            self.root.update()
            self.write("\n" + t("console_copied") + "\n")
        except Exception as e:
            try:
                messagebox.showerror(
                    t("dlg_error"), str(e),
                    parent=self.window if self.window else self.root
                )
            except Exception:
                pass

    def save_to_file(self):
        try:
            if not self.text_widget or not self.text_widget.winfo_exists():
                return
            path = filedialog.asksaveasfilename(
                parent=self.window if self.window else self.root,
                title=t("console_save"),
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                initialfile="console.txt",
            )
            if not path:
                return
            content = self.text_widget.get("1.0", tk.END)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            self.write(f"\n{t('console_saved')} {os.path.basename(path)}\n")
        except Exception as e:
            messagebox.showerror(
                t("dlg_error"), str(e),
                parent=self.window if self.window else self.root
            )

    # ============================================================
    # ПОКАЗ / СКРЫТИЕ
    # ============================================================
    def show(self):
        try:
            if self.window and self.window.winfo_exists():
                self.window.deiconify()
                self.window.lift()
            else:
                self.create()

            if self.text_widget is not None:
                try:
                    self.text_widget.focus_set()
                except Exception:
                    pass
        except Exception:
            self.create()

    def hide(self):
        try:
            if self.window and self.window.winfo_exists():
                self.window.withdraw()
        except Exception:
            pass