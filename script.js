const translations = {
    en: {
        "hero-title": "Powerful tabular data analysis, simplified.",
        "hero-subtitle": "ArrayVator is a simple alternative to pandas and VBA. Process tables, filter data, and build reports with intuitive syntax.",
        "btn-download": "Download Latest Release",
        "btn-online": "Try Online",
        "features-title": "Key Features",
        "feat1-title": "Tabular Operations",
        "feat1-desc": "Intuitive syntax for filtering, transforming, and analyzing tabular data.",
        "feat2-title": "Built-in Analytics",
        "feat2-desc": "Sum, avg, median, pivot, and window functions out of the box.",
        "feat3-title": "File I/O",
        "feat3-desc": "Read and write CSV, Excel, Parquet, SQLite, and TXT files.",
        "feat4-title": "Reports & Charts",
        "feat4-desc": "Generate visual reports and export to PDF directly from code.",
        "why-title": "Why ArrayVator?",
        "why-desc": "ArrayVator is a simple and fast alternative to pandas and VBA. It’s designed for those who work with tables every day and want to focus on results, not boilerplate code.",
        "example-title": "Example: Filtering Data",
        "example-desc": "One line instead of dozens of lines in pandas or VBA.",
        "online-title": "Try ArrayVator Online",
        "online-desc": "Play with ArrayVator code directly in your browser. The web version works on any OS — Windows, macOS, Linux, or even on a tablet. All you need is a browser.",
        "btn-try-online": "Open Online Editor",
        "release-title": "Latest Release",
        "release-desc": "Check out the newest version with all the latest features and bug fixes.",
        "btn-all-releases": "All Releases",
        "footer-rights": "All rights reserved."
    },
    ru: {
        "hero-title": "Мощный анализ табличных данных — это просто.",
        "hero-subtitle": "ArrayVator — это простая замена pandas и VBA. Обрабатывайте таблицы, фильтруйте данные и создавайте отчёты с интуитивным синтаксисом.",
        "btn-download": "Скачать последний релиз",
        "btn-online": "Попробовать онлайн",
        "features-title": "Ключевые возможности",
        "feat1-title": "Табличные операции",
        "feat1-desc": "Интуитивный синтаксис для фильтрации, преобразования и анализа табличных данных.",
        "feat2-title": "Встроенная аналитика",
        "feat2-desc": "Сумма, среднее, медиана, сводные таблицы и оконные функции из коробки.",
        "feat3-title": "Работа с файлами",
        "feat3-desc": "Чтение и запись CSV, Excel, Parquet, SQLite и TXT файлов.",
        "feat4-title": "Отчёты и графики",
        "feat4-desc": "Генерация визуальных отчётов и экспорт в PDF прямо из кода.",
        "why-title": "Почему ArrayVator?",
        "why-desc": "ArrayVator — это простая и быстрая альтернатива pandas и VBA. Он создан для тех, кто работает с таблицами каждый день и хочет сосредоточиться на результате, а не на шаблонном коде.",
        "example-title": "Пример: Фильтрация данных",
        "example-desc": "Одна строка вместо десятков строк в pandas или VBA.",
        "online-title": "Попробуйте ArrayVator онлайн",
        "online-desc": "Экспериментируйте с кодом ArrayVator прямо в браузере. Веб-версия работает в любой ОС — Windows, macOS, Linux или даже на планшете. Всё, что нужно — это браузер.",
        "btn-try-online": "Открыть онлайн-редактор",
        "release-title": "Последний релиз",
        "release-desc": "Ознакомьтесь с новой версией, включающей все последние функции и исправления.",
        "btn-all-releases": "Все релизы",
        "footer-rights": "Все права защищены."
    }
};

function setLang(lang) {
    document.querySelectorAll('[data-key]').forEach(el => {
        const key = el.getAttribute('data-key');
        if (translations[lang] && translations[lang][key]) {
            el.textContent = translations[lang][key];
        }
    });
    document.getElementById('btn-en').classList.toggle('active', lang === 'en');
    document.getElementById('btn-ru').classList.toggle('active', lang === 'ru');
    document.documentElement.lang = lang;
    localStorage.setItem('arrayvator-lang', lang);
}

// По умолчанию — английский
document.addEventListener('DOMContentLoaded', () => {
    const saved = localStorage.getItem('arrayvator-lang');
    if (saved) {
        setLang(saved);
    } else {
        setLang('en');
    }
});