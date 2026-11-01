# syntax/autocomplete/items_input.py
"""
Автодополнение и справка для INPUT — консольный ввод.
"""

RU = {
    'input': {
        'signature': 'input([подсказка])',
        'description': (
            'Консольный ввод строки.\n'
            '  • Читает одну строку из консоли редактора.\n'
            '  • Автоопределение типа:\n'
            '      "42"      → 42 (int)\n'
            '      "3.14"    → 3.14 (float)\n'
            '      "true"    → True\n'
            '      "false"   → False\n'
            '      "none"    → None\n'
            '      ""        → "" (пустая строка)\n'
            '      "текст"   → строка\n'
            '  • Enter — завершить ввод.\n'
            '  • Ctrl+F5 — остановить программу (input вернёт None).\n'
            '  • Возвращает значение — сохраните результат.'
        ),
        'example': (
            'name = input("Введите имя: ")\n'
            'age  = input("Введите возраст: ")\n'
            'city = input("Введите город: ")'
        ),
        'matrix_example': (
            '# Ввод одной строки в новую строку матрицы\n'
            'm = [\n'
            '    "Имя", "Возраст", "Город";\n'
            '    "Аня", 25, "Москва"\n'
            ']\n'
            '\n'
            'name = input("Имя: ")\n'
            'age  = input("Возраст: ")\n'
            'city = input("Город: ")\n'
            '\n'
            'm[end+1, :] = [name, age, city]\n'
            'print(m)'
        ),
    },
}

EN = {
    'input': {
        'signature': 'input([prompt])',
        'description': (
            'Console input of a string.\n'
            '  • Reads one line from the editor console.\n'
            '  • Type auto-detection:\n'
            '      "42"      → 42 (int)\n'
            '      "3.14"    → 3.14 (float)\n'
            '      "true"    → True\n'
            '      "false"   → False\n'
            '      "none"    → None\n'
            '      ""        → "" (empty string)\n'
            '      "text"    → string\n'
            '  • Enter — finish input.\n'
            '  • Ctrl+F5 — stop the program (input returns None).\n'
            '  • Returns a value — save the result.'
        ),
        'example': (
            'name = input("Enter name: ")\n'
            'age  = input("Enter age: ")\n'
            'city = input("Enter city: ")'
        ),
        'matrix_example': (
            '# Input one row into a new matrix row\n'
            'm = [\n'
            '    "Name", "Age", "City";\n'
            '    "Anna", 25, "Moscow"\n'
            ']\n'
            '\n'
            'name = input("Name: ")\n'
            'age  = input("Age: ")\n'
            'city = input("City: ")\n'
            '\n'
            'm[end+1, :] = [name, age, city]\n'
            'print(m)'
        ),
    },
}