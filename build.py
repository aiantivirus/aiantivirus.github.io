"""Builds the whole site from one layout and per-page dictionaries (ru + en).

Run: python build.py
Output: /<lang>/index.html, /<lang>/<page>/index.html, /404.html, /sitemap.xml
Optional input: releases/stable.json (see README) for the download page.
No dependencies beyond the Python standard library.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://aiantivirus.pages.dev"
REPO = "https://github.com/aiantivirus/ai-antivirus"
VERSION = "0.2.17"
LANGS = ("ru", "en")
PAGE_ORDER = ("", "download", "how-it-works", "privacy")  # "" is the home page

LOGO = ('<svg viewBox="0 0 64 64" aria-hidden="true"><rect x="2" y="2" width="60" height="60" rx="14" fill="#101b33" stroke="#24365a" stroke-width="2"/>'
        '<path d="M32 11l18 7v15c0 10.5-7.6 17.6-18 21-10.4-3.4-18-10.5-18-21V18z" fill="none" stroke="#3b82f6" stroke-width="3.5" stroke-linejoin="round"/>'
        '<path d="M24 32l6 6 11-12" fill="none" stroke="#3ecf8e" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg>')

BUILD_CMD = """git clone {repo}.git
cd ai-antivirus
python -m unittest discover -s tests
powershell -NoProfile -ExecutionPolicy Bypass -File build.ps1"""

# ---------------------------------------------------------------- shared strings

C = {
    "ru": {
        "sections": "Разделы",
        "nav": {"download": "Скачать", "how-it-works": "Как устроено", "privacy": "Данные"},
        "nav_source": "Исходный код",
        "foot_license": "Лицензия GPL-3.0", "foot_source": "Исходный код", "foot_sign": "Политика подписи", "foot_issue": "Сообщить об ошибке",
        "foot_note": "AI Antivirus — независимый открытый проект. Он не связан с Microsoft и не заменяет Защитник Windows.",
        "skip": "К содержимому",
        "r1_h": "Ничего не удаляется без вас", "r1_p": "Автоматика делает только обратимое: карантин. Удалить файл насовсем может только человек.",
        "r2_h": "У модели нет рук", "r2_p": "ИИ читает выжимку находки и отвечает текстом. Действует обычный код по своим правилам. Модель может поднять тревогу, но не может её снять.",
        "r3_h": "Данные остаются у вас", "r3_p": "Программа ничего не отправляет наружу без вашего разрешения. Разбор находки моделью включается и выключается вами.",
        "how": [
            ("Служба наблюдает", "Работает от имени системы с загрузки компьютера. Видит новые файлы, запуски программ, скрипты PowerShell и новые записи автозагрузки. Только записывает."),
            ("Окно показывает и действует", "Показывает находку, объясняет её и предлагает действие: карантин, возврат, завершение процесса. Всё с правами обычного пользователя."),
            ("Windows подтверждает", "Всё, что требует прав администратора, делает короткий отдельный процесс после запроса Windows. Ослабить защиту без этого запроса нельзя."),
        ],
        "more": "Подробнее",
    },
    "en": {
        "sections": "Sections",
        "nav": {"download": "Download", "how-it-works": "How it works", "privacy": "Privacy"},
        "nav_source": "Source code",
        "foot_license": "GPL-3.0 license", "foot_source": "Source code", "foot_sign": "Code signing policy", "foot_issue": "Report a problem",
        "foot_note": "AI Antivirus is an independent open-source project. It is not affiliated with Microsoft and does not replace Microsoft Defender.",
        "skip": "Skip to content",
        "r1_h": "Nothing is deleted without you", "r1_p": "Automation only does what can be undone: quarantine. Only a person can delete a file for good.",
        "r2_h": "The model has no hands", "r2_p": "The AI reads a digest of the finding and answers with text. Ordinary code acts, by its own rules. The model can raise an alarm, but it cannot dismiss one.",
        "r3_h": "Your data stays with you", "r3_p": "The program sends nothing out without your permission. You turn AI analysis of findings on and off.",
        "how": [
            ("The service watches", "It runs as the system from boot. It sees new files, program starts, PowerShell scripts and new autorun entries. It only records."),
            ("The window shows and acts", "It shows a finding, explains it and offers an action: quarantine, restore, stop a process. All with ordinary user rights."),
            ("Windows confirms", "Anything that needs administrator rights is done by a short separate process after a Windows prompt. Protection cannot be weakened without that prompt."),
        ],
        "more": "Read more",
    },
}

# ---------------------------------------------------------------- home page

HOME = {
    "ru": {
        "title": "AI Antivirus — антивирус, который объясняет",
        "desc": "Домашний антивирус с ИИ для Windows 10 и 11. На каждую находку отвечает простыми словами: что произошло, насколько это плохо и что сделать.",
        "badge": "Бета " + VERSION + " · открытый исходный код",
        "h1": "Антивирус, который объясняет",
        "lead": "Обычный антивирус говорит «опасно» или «не опасно». AI Antivirus отвечает на три вопроса: что произошло, насколько это плохо и что сделать. Простыми словами и с кнопкой под ответом.",
        "cta_main": "Исходный код на GitHub", "cta_second": "Как получить программу",
        "note": "Установщика одним файлом пока нет: мы готовим подписанный выпуск. Сегодня программу можно собрать из исходников. Чтобы не пропустить выпуск, нажмите Watch → Custom → Releases в репозитории.",
        "card_title": "Подозрительный файл в «Загрузках»",
        "card_path": r"C:\Users\you\Downloads\invoice_2026.pdf.exe",
        "q1": "Что произошло", "a1": "Браузер скачал программу, которая притворяется документом PDF: у файла двойное расширение.",
        "q2": "Насколько это плохо", "a2": "Риск 8 из 10. Так обычно прячут вредоносные программы. Файл не запускался.",
        "q3": "Что сделать", "a3": "Отправить в карантин. Если это окажется ошибкой, файл вернётся на место одной кнопкой.",
        "act1": "В карантин", "act2": "Оставить",
        "s1_h": "Три правила, которые не меняются",
        "s1_sub": "Программа с правами системы должна быть предсказуемой. Эти правила зашиты в архитектуру, а не в настройки.",
        "how_h": "Как устроено",
        "how_sub": "Три процесса с разными правами. Тот, что видит всё, ничего не трогает. Тот, что действует, работает с вашими правами и по вашему нажатию.",
        "has_h": "Что уже есть в бете",
        "has": [
            ("Слежение в реальном времени", "новые файлы, запуски программ, скрипты PowerShell, автозагрузка"),
            ("Проверка файлов", "хэши известных угроз, подпись, правила и YARA"),
            ("Карантин с возвратом", "и лечение записей автозагрузки, тоже обратимое"),
            ("Разбор находки моделью", "по кнопке «Объяснить» или автоматически для подозрительного"),
            ("Работа рядом с Защитником Windows", "второй слой, а не замена"),
        ],
        "not_h": "Чего пока нет",
        "not": [
            ("Установщика и подписи кода", "готовим; до этого сборка из исходников"),
            ("Английского интерфейса", "программа пока на русском"),
            ("Защиты до запуска", "файл проверяется сразу после появления или запуска, а не до него"),
            ("Слежения за сетью в реальном времени", "в планах следующей версии"),
        ],
        "priv_h": "Что уходит с компьютера",
        "priv_sub": "По умолчанию — ничего. Если вы включаете разбор находок моделью, ей отправляется выжимка: путь к файлу, сработавшие правила и до 4000 знаков текста скрипта или командной строки. Сами файлы не отправляются. Можно подключить локальную модель, тогда наружу не уходит ничего.",
        "build_h": "Собрать из исходников",
        "build_sub": "Windows 10 или 11 x64 и Python 3.12. Версии пакетов закреплены по хэшам.",
    },
    "en": {
        "title": "AI Antivirus — the antivirus that explains",
        "desc": "A home antivirus with AI for Windows 10 and 11. For every finding it says in plain words what happened, how bad it is and what to do.",
        "badge": "Beta " + VERSION + " · open source",
        "h1": "The antivirus that explains",
        "lead": "A regular antivirus says “dangerous” or “not dangerous”. AI Antivirus answers three questions: what happened, how bad it is, and what to do. In plain words, with a button under the answer.",
        "cta_main": "Source code on GitHub", "cta_second": "How to get the program",
        "note": "There is no one-file installer yet: a signed release is in the works. Today you can build the program from source. To catch the release, click Watch → Custom → Releases in the repository.",
        "card_title": "Suspicious file in Downloads",
        "card_path": r"C:\Users\you\Downloads\invoice_2026.pdf.exe",
        "q1": "What happened", "a1": "Your browser downloaded a program that pretends to be a PDF document: the file has a double extension.",
        "q2": "How bad it is", "a2": "Risk 8 of 10. This is a common way to hide malware. The file has not been run.",
        "q3": "What to do", "a3": "Move it to quarantine. If that turns out to be a mistake, one button puts the file back.",
        "act1": "Quarantine", "act2": "Keep",
        "s1_h": "Three rules that do not change",
        "s1_sub": "A program with system rights has to be predictable. These rules are built into the architecture, not into the settings.",
        "how_h": "How it works",
        "how_sub": "Three processes with different rights. The one that sees everything touches nothing. The one that acts runs with your rights, when you click.",
        "has_h": "What the beta already does",
        "has": [
            ("Real-time watching", "new files, program starts, PowerShell scripts, autoruns"),
            ("File checks", "known-threat hashes, signatures, rules and YARA"),
            ("Quarantine with restore", "and autorun repair, also reversible"),
            ("AI analysis of a finding", "on the Explain button, or automatically for suspicious items"),
            ("Works next to Microsoft Defender", "a second layer, not a replacement"),
        ],
        "not_h": "What is not there yet",
        "not": [
            ("An installer and code signing", "in progress; until then, build from source"),
            ("An English interface", "the program itself is in Russian for now"),
            ("Blocking before launch", "a file is checked right after it appears or starts, not before"),
            ("Real-time network watching", "planned for the next version"),
        ],
        "priv_h": "What leaves your computer",
        "priv_sub": "By default, nothing. If you turn on AI analysis, the model receives a digest: the file path, the rules that fired and up to 4000 characters of the script text or command line. Files themselves are never sent. You can connect a local model, and then nothing leaves the machine at all.",
        "build_h": "Build from source",
        "build_sub": "Windows 10 or 11 x64 and Python 3.12. Package versions are pinned by hash.",
    },
}

# ---------------------------------------------------------------- helpers


def e(s):
    return html.escape(s, quote=True)


def url(lang, slug):
    return f"/{lang}/" + (slug + "/" if slug else "")


def inline(s, lang):
    """Escape text, then allow [text](url) links, `code`, and @/page/ links to the same language."""
    s = e(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)

    def link(m):
        href = m.group(2)
        if href.startswith("@/"):
            href = f"/{lang}/" + href[2:]
        return f'<a href="{href}">{m.group(1)}</a>'

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)


def fmt_size(n):
    return f"{n / 1048576:.1f} MB" if n >= 1048576 else f"{max(1, round(n / 1024))} KB"


def load_release():
    path = ROOT / "releases" / "stable.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    for key in ("version", "published", "setup"):
        if key not in data:
            raise SystemExit(f"releases/stable.json: missing field '{key}'")
    for part in ("setup", "bundle"):
        if part in data:
            if not data[part].get("urls"):
                raise SystemExit(f"releases/stable.json: '{part}.urls' must be a non-empty list")
            for u in data[part]["urls"]:
                if not u.startswith("https://"):
                    raise SystemExit(f"releases/stable.json: only https:// links are allowed ({u})")
            if not re.fullmatch(r"[0-9a-fA-F]{64}", data[part].get("sha256", "")):
                raise SystemExit(f"releases/stable.json: '{part}.sha256' must be 64 hex characters")
    return data


# ---------------------------------------------------------------- block renderers
# A block page is a list of (kind, ...) tuples. Both languages must have the same kinds and list lengths.


def render_blocks(blocks, lang, ctx):
    out = []
    for b in blocks:
        k = b[0]
        if k == "lead":
            out.append(f'<p class="lead">{inline(b[1], lang)}</p>')
        elif k == "h2":
            out.append(f"<h2>{inline(b[1], lang)}</h2>")
        elif k == "p":
            out.append(f"<p>{inline(b[1], lang)}</p>")
        elif k == "ul":
            out.append('<ul class="plain">' + "".join(f"<li>{inline(i, lang)}</li>" for i in b[1]) + "</ul>")
        elif k == "ulwarn":
            out.append('<ul class="plain warn">' + "".join(f"<li>{inline(i, lang)}</li>" for i in b[1]) + "</ul>")
        elif k == "code":
            out.append(f"<pre><code>{e(b[1])}</code></pre>")
        elif k == "callout":
            out.append(f'<p class="callout">{inline(b[1], lang)}</p>')
        elif k == "procs":
            out.append(render_procs(b[1], b[2], lang))
        elif k == "steps":
            out.append('<ol class="flow">' + "".join(
                f'<li><b>{inline(h, lang)}</b><span>{inline(p, lang)}</span></li>' for h, p in b[1]) + "</ol>")
        elif k == "rules":
            out.append('<div class="grid3">' + "".join(
                f'<div class="tile"><h3>{e(C[lang][r + "_h"])}</h3><p>{e(C[lang][r + "_p"])}</p></div>' for r in ("r1", "r2", "r3")) + "</div>")
        elif k == "special":
            out.append(ctx[b[1]](lang))
        else:
            raise ValueError(k)
    return "\n".join(out)


def render_procs(caption, items, lang):
    boxes = "".join(
        f'<li class="proc"><span class="rights">{e(rights)}</span><b>{e(name)}</b><span>{inline(text, lang)}</span></li>'
        for name, rights, text in items)
    return (f'<figure class="diagram"><ol class="procs">{boxes}</ol>'
            f'<figcaption>{inline(caption, lang)}</figcaption></figure>')


def sig(b):
    """Structure signature of a block, to detect ru/en drift."""
    if b[0] in ("ul", "ulwarn", "steps"):
        return (b[0], len(b[1]))
    if b[0] == "procs":
        return (b[0], len(b[2]))
    if b[0] == "special":
        return (b[0], b[1])
    return (b[0],)


# ---------------------------------------------------------------- page: how it works

HOW = {
    "ru": {
        "title": "Как устроен AI Antivirus",
        "desc": "Три процесса с разными правами, путь находки от датчика до решения человека и то, чего программа намеренно не делает.",
        "h1": "Как устроен AI Antivirus",
        "blocks": [
            ("lead", "Программа с правами системы должна быть предсказуемой. Поэтому она разбита на три процесса с разными правами, а решение всегда остаётся за человеком."),
            ("h2", "Три процесса"),
            ("p", "Тот, кто видит всё, ничего не трогает. Тот, кто действует, работает с правами обычного пользователя."),
            ("procs", "Схема: служба записывает находки, окно показывает их и действует с правами пользователя, а действия, которым нужны права администратора, выполняет короткий отдельный процесс после запроса Windows.", [
                ("Служба", "права системы", "Работает с загрузки компьютера. Видит новые файлы, запуски программ, скрипты PowerShell и новые записи автозагрузки. Только наблюдает и записывает."),
                ("Окно", "права пользователя", "Показывает находку, объясняет её и предлагает действие: карантин, возврат, завершение процесса."),
                ("Короткий процесс с правами администратора", "после запроса Windows", "Делает то немногое, что требует прав администратора. Запускается только после запроса Windows. Ослабить защиту без этого запроса нельзя."),
            ]),
            ("h2", "Путь находки"),
            ("p", "Дешёвые проверки идут первыми. Дорогие, включая модель, подключаются только там, где они нужны."),
            ("steps", [
                ("Датчик", "Служба замечает событие: новый файл, запуск программы, скрипт PowerShell, запись в автозагрузке."),
                ("Дешёвые проверки", "Исключения; хэши известных угроз; подпись и расположение файла; правила; YARA."),
                ("Журнал", "Результат записывается в журнал. Это делает служба."),
                ("Окно", "Находка появляется в окне с понятным описанием и кнопками действий."),
                ("Объяснение модели (по желанию)", "Если вы включили разбор находок моделью, она получает выжимку и отвечает текстом. Подробности — на странице [«Данные»](@/privacy/)."),
                ("Решение человека", "Вы выбираете: карантин, оставить, вернуть из карантина. Без вашего решения ничего не удаляется."),
            ]),
            ("h2", "Три правила, которые не меняются"),
            ("rules",),
            ("h2", "Чего программа намеренно не делает"),
            ("ulwarn", [
                "**Не заменяет Защитник Windows.** Она работает рядом с ним как второй слой.",
                "**Ничего не удаляет сама.** Автоматика отправляет файл в карантин, откуда его можно вернуть. Удалить насовсем может только человек.",
                "**Пока не блокирует до запуска.** Файл проверяется сразу после появления или запуска, а не до него.",
                "**Пока не следит за сетью.** Слежение за сетью в реальном времени в планах следующей версии.",
            ]),
            ("p", "Подробное описание — в [документации проекта](" + REPO + "/blob/main/docs/PRODUCT.md) на GitHub."),
        ],
    },
    "en": {
        "title": "How AI Antivirus works",
        "desc": "Three processes with different rights, the path of a finding from sensor to human decision, and what the program deliberately does not do.",
        "h1": "How AI Antivirus works",
        "blocks": [
            ("lead", "A program with system rights has to be predictable. That is why it is split into three processes with different rights, and the decision always stays with a person."),
            ("h2", "Three processes"),
            ("p", "The one that sees everything touches nothing. The one that acts runs with ordinary user rights."),
            ("procs", "Diagram: the service records findings, the window shows them and acts with user rights, and anything that needs administrator rights is done by a short separate process after a Windows prompt.", [
                ("Service", "system rights", "Runs from boot. It sees new files, program starts, PowerShell scripts and new autorun entries. It only watches and records."),
                ("Window", "user rights", "It shows a finding, explains it and offers an action: quarantine, restore, stop a process."),
                ("Short elevated process", "after a Windows prompt", "It does the few things that need administrator rights. It starts only after a Windows prompt. Protection cannot be weakened without that prompt."),
            ]),
            ("h2", "The path of a finding"),
            ("p", "Cheap checks go first. Expensive ones, the model included, come in only where they are needed."),
            ("steps", [
                ("Sensor", "The service notices an event: a new file, a program start, a PowerShell script, an autorun entry."),
                ("Cheap checks", "Exclusions; known-threat hashes; signature and file location; rules; YARA."),
                ("Journal", "The result is written to the journal. The service does this."),
                ("Window", "The finding appears in the window with a plain description and action buttons."),
                ("AI explanation (optional)", "If you turned on AI analysis, the model gets a digest and answers with text. Details are on the [Privacy](@/privacy/) page."),
                ("The person decides", "You choose: quarantine, keep, restore from quarantine. Nothing is deleted without your decision."),
            ]),
            ("h2", "Three rules that do not change"),
            ("rules",),
            ("h2", "What the program deliberately does not do"),
            ("ulwarn", [
                "**It does not replace Microsoft Defender.** It runs next to it as a second layer.",
                "**It deletes nothing on its own.** Automation moves a file to quarantine, from where it can be restored. Only a person can delete for good.",
                "**It does not block before launch yet.** A file is checked right after it appears or starts, not before.",
                "**It does not watch the network yet.** Real-time network watching is planned for the next version.",
            ]),
            ("p", "For the full description, see the [project documentation](" + REPO + "/blob/main/docs/PRODUCT.md) on GitHub."),
        ],
    },
}

# ---------------------------------------------------------------- page: privacy

CF_PRIVACY = "https://www.cloudflare.com/privacypolicy/"
GH_PRIVACY = "https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement"
PRODUCT_DOC = REPO + "/blob/main/docs/PRODUCT.md"

PRIVACY = {
    "ru": {
        "title": "Данные и приватность — AI Antivirus",
        "desc": "Что собирает этот сайт и что уходит с компьютера, когда работает программа AI Antivirus. Коротко и без юридических оборотов.",
        "h1": "Данные и приватность",
        "blocks": [
            ("lead", "Текст актуален на декабрь 2026 года. Он будет обновлён, когда у проекта появятся учётные записи или облачная служба ИИ. Ниже две отдельные части: сайт и программа."),
            ("h2", "Часть 1. Этот сайт"),
            ("ul", [
                "На сайте нет учётных записей, форм, аналитики и рекламы.",
                "Нет сторонних скриптов, шрифтов и картинок: всё загружается с самого сайта.",
                "Единственный cookie — `lang`. Он хранит выбранный язык один год. Его ставит только нажатие на переключатель языка, сам по себе он не появляется.",
                "Сайт размещён на Cloudflare Pages, его копия — на GitHub Pages. Эти службы принимают запросы и ведут собственные серверные журналы, как любой хостинг. Их правила: [Cloudflare](" + CF_PRIVACY + "), [GitHub](" + GH_PRIVACY + ").",
                "Корневой адрес сайта на Cloudflare использует код страны из запроса только для выбора языка (русский или английский). Мы его не сохраняем.",
            ]),
            ("h2", "Часть 2. Программа"),
            ("ul", [
                "По умолчанию программа ничего не отправляет с компьютера.",
                "Базы хэшей и правил она скачивает из открытых источников. Их список — в [документации](" + PRODUCT_DOC + ").",
                "Если вы включите разбор находок моделью, поставщику модели, которого вы настроили, уходит выжимка находки: путь к файлу, сработавшие правила и до 4000 знаков текста скрипта или командной строки.",
                "Сами файлы не отправляются никогда.",
                "Можно подключить локальную модель. Тогда с компьютера не уходит ничего.",
                "В программе нет телеметрии и нет учётных записей.",
            ]),
            ("p", "Подробности — в [документации программы](" + PRODUCT_DOC + ") в репозитории. Если вы нашли расхождение между этим текстом и поведением программы, [сообщите нам](" + REPO + "/issues)."),
        ],
    },
    "en": {
        "title": "Privacy and data — AI Antivirus",
        "desc": "What this website collects and what leaves your computer when you run AI Antivirus. Short, without legal wording.",
        "h1": "Privacy and data",
        "blocks": [
            ("lead", "This text is current as of December 2026. It will be updated when the project gets accounts or a hosted AI service. Below are two separate parts: the website and the program."),
            ("h2", "Part 1. This website"),
            ("ul", [
                "The website has no accounts, no forms, no analytics and no advertising.",
                "There are no third-party scripts, fonts or images: everything loads from the site itself.",
                "The only cookie is `lang`. It stores the language you chose for one year. It is set only when you click the language switch, never on its own.",
                "The site is hosted on Cloudflare Pages, with a copy on GitHub Pages. These providers process requests and keep their own server logs, as any host does. Their policies: [Cloudflare](" + CF_PRIVACY + "), [GitHub](" + GH_PRIVACY + ").",
                "The root address of the site on Cloudflare uses the country code of the request only to pick a language (Russian or English). We do not store it.",
            ]),
            ("h2", "Part 2. The program"),
            ("ul", [
                "By default the program sends nothing off your computer.",
                "It downloads hash and rule bases from public sources. The list is in the [documentation](" + PRODUCT_DOC + ").",
                "If you turn on AI analysis of findings, a digest of a finding goes to the model provider you configured: the file path, the rules that fired and up to 4000 characters of a script or command line.",
                "Files themselves are never uploaded.",
                "You can use a local model. Then nothing leaves the computer.",
                "The program has no telemetry and no accounts.",
            ]),
            ("p", "For details, see the [program documentation](" + PRODUCT_DOC + ") in the repository. If you find a difference between this text and what the program does, [tell us](" + REPO + "/issues)."),
        ],
    },
}

# ---------------------------------------------------------------- page: download

DL = {
    "ru": {
        "title": "Скачать AI Antivirus",
        "desc": "Как получить AI Antivirus сегодня: сборка из исходников или выпуск на GitHub. Требования, проверка SHA-256 и предупреждение SmartScreen.",
        "h1": "Скачать AI Antivirus",
        "lead_none": "Установщика пока нет. Программа в бете, подписанный выпуск ещё готовится.",
        "lead_rel": "Доступна бета-версия {version}. Это бета: прочитайте, что программа пока не умеет, на странице [«Как устроено»](@/how-it-works/).",
        "rel_h": "Последний выпуск", "rel_ver": "Версия", "rel_date": "Дата", "rel_size": "Размер", "rel_hash": "SHA-256",
        "rel_setup": "Установщик", "rel_bundle": "Архив", "rel_get": "Скачать", "rel_mirror": "Зеркало {n}", "rel_sig": "Подпись", "rel_notes": "Что нового",
        "none_h": "Как получить программу сейчас",
        "none_p": "Есть два честных способа.",
        "way1_h": "Способ 1. Собрать из исходников",
        "way1_p": "Нужны Windows 10 или 11 x64 и Python 3.12. Команды:",
        "way1_after": "Версии пакетов закреплены по хэшам. Подробности сборки — в репозитории.",
        "way2_h": "Способ 2. Следить за выпусками на GitHub",
        "way2_p": "Когда появится подписанный установщик, он будет в разделе [Releases](" + REPO + "/releases). Чтобы получить письмо, нажмите Watch → Custom → Releases в репозитории.",
        "req_h": "Системные требования",
        "req": [
            "Windows 10 или Windows 11, 64-битная (x64).",
            "WebView2 Runtime. В Windows 11 он встроен. В Windows 10 его может не быть, тогда его нужно поставить.",
            "Интерфейс программы пока только на русском. Английский в работе.",
        ],
        "ask_h": "О чём спросит установщик",
        "ask_p": "Когда установщик появится, он задаст немного вопросов:",
        "ask": [
            "Один запрос Windows на права администратора.",
            "Установить ли WebView2, если его нет. Это по желанию.",
        ],
        "ver_h": "Как проверить скачанный файл",
        "ver_p": "У каждого выпуска будет указана сумма SHA-256. Проверьте её в PowerShell:",
        "ver_code": "Get-FileHash <файл> -Algorithm SHA256",
        "ver_after": "Сравните результат с суммой на этой странице или в описании выпуска на GitHub. Если не совпало, не запускайте файл и сообщите нам.",
        "sm_h": "Предупреждение SmartScreen",
        "sm_p": "Пока файлы программы не подписаны, Windows SmartScreen покажет предупреждение «Windows защитила ваш компьютер». Так он реагирует на любой малоизвестный файл без цифровой подписи, это не значит, что файл заражён. Поэтому сначала проверьте SHA-256, а запускайте только файл, который скачали по ссылке с этой страницы или из репозитория проекта. Политика подписи описана [в репозитории](" + REPO + "/blob/main/CODE_SIGNING_POLICY.md).",
    },
    "en": {
        "title": "Download AI Antivirus",
        "desc": "How to get AI Antivirus today: build from source or watch GitHub releases. Requirements, SHA-256 verification and the SmartScreen warning.",
        "h1": "Download AI Antivirus",
        "lead_none": "There is no installer yet. The program is in beta, and a signed release is still being prepared.",
        "lead_rel": "Beta version {version} is available. It is a beta: read what the program cannot do yet on the [How it works](@/how-it-works/) page.",
        "rel_h": "Latest release", "rel_ver": "Version", "rel_date": "Date", "rel_size": "Size", "rel_hash": "SHA-256",
        "rel_setup": "Installer", "rel_bundle": "Archive", "rel_get": "Download", "rel_mirror": "Mirror {n}", "rel_sig": "Signature", "rel_notes": "What is new",
        "none_h": "How to get the program today",
        "none_p": "There are two honest ways.",
        "way1_h": "Way 1. Build from source",
        "way1_p": "You need Windows 10 or 11 x64 and Python 3.12. Commands:",
        "way1_after": "Package versions are pinned by hash. Build details are in the repository.",
        "way2_h": "Way 2. Watch GitHub releases",
        "way2_p": "When a signed installer appears, it will be in [Releases](" + REPO + "/releases). To get an email, click Watch → Custom → Releases in the repository.",
        "req_h": "System requirements",
        "req": [
            "Windows 10 or Windows 11, 64-bit (x64).",
            "WebView2 Runtime. Windows 11 has it built in. Windows 10 may not have it, and then it has to be installed.",
            "The program's own interface is Russian-only for now. English is in progress.",
        ],
        "ask_h": "What the installer will ask",
        "ask_p": "When the installer exists, it will ask for very little:",
        "ask": [
            "One Windows prompt for administrator rights.",
            "Whether to install WebView2 if it is missing. This is optional.",
        ],
        "ver_h": "How to verify a download",
        "ver_p": "Every release will list its SHA-256 sum. Check the file in PowerShell:",
        "ver_code": "Get-FileHash <file> -Algorithm SHA256",
        "ver_after": "Compare the result with the sum on this page or in the release description on GitHub. If they differ, do not run the file, and tell us.",
        "sm_h": "The SmartScreen warning",
        "sm_p": "While the program files are not signed, Windows SmartScreen will show a “Windows protected your PC” warning. It does this for any little-known file without a digital signature. It does not mean the file is infected. So check the SHA-256 first, and run only a file you downloaded from a link on this page or from the project repository. The signing policy is described [in the repository](" + REPO + "/blob/main/CODE_SIGNING_POLICY.md).",
    },
}


def dl_release_card(t, rel, lang):
    note = (rel.get("notes") or {}).get(lang) or (rel.get("notes") or {}).get("en") or ""
    rows = [(t["rel_ver"], e(str(rel["version"]))), (t["rel_date"], e(str(rel["published"])[:10]))]
    parts = []
    for key, label in (("setup", t["rel_setup"]), ("bundle", t["rel_bundle"])):
        if key not in rel:
            continue
        p = rel[key]
        links = " · ".join(
            f'<a href="{e(u)}">{e(t["rel_get"] if i == 0 else t["rel_mirror"].format(n=i))}</a>' for i, u in enumerate(p["urls"]))
        size = f' ({e(fmt_size(int(p["size"])))})' if p.get("size") else ""
        parts.append(f'<div class="rel-file"><h3>{e(label)}{size}</h3><p>{links}</p>'
                     f'<p class="kv"><span>{e(t["rel_hash"])}</span> <code class="hash">{e(p["sha256"].lower())}</code></p></div>')
    facts = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows)
    if rel.get("sig"):
        facts += f'<div><dt>{e(t["rel_sig"])}</dt><dd>{e(str(rel["sig"]))}</dd></div>'
    out = f'<div class="release"><dl class="facts">{facts}</dl>{"".join(parts)}'
    if note:
        out += f'<p class="rel-notes"><b>{e(t["rel_notes"])}.</b> {e(note)}</p>'
    return out + "</div>"


def download_body(lang, rel):
    t = DL[lang]
    out = []
    if rel:
        out.append(f'<p class="lead">{inline(t["lead_rel"].format(version=rel["version"]), lang)}</p>')
        out.append(f'<h2>{e(t["rel_h"])}</h2>')
        out.append(dl_release_card(t, rel, lang))
    else:
        out.append(f'<p class="lead">{inline(t["lead_none"], lang)}</p>')
    out.append(f'<h2>{e(t["none_h"])}</h2><p>{inline(t["none_p"], lang)}</p>')
    out.append(f'<h3>{e(t["way1_h"])}</h3><p>{inline(t["way1_p"], lang)}</p>')
    out.append(f'<pre><code>{e(BUILD_CMD.format(repo=REPO))}</code></pre><p>{inline(t["way1_after"], lang)}</p>')
    out.append(f'<h3>{e(t["way2_h"])}</h3><p>{inline(t["way2_p"], lang)}</p>')
    out.append(f'<h2>{e(t["req_h"])}</h2><ul class="plain">' + "".join(f"<li>{inline(i, lang)}</li>" for i in t["req"]) + "</ul>")
    out.append(f'<h2>{e(t["ask_h"])}</h2><p>{inline(t["ask_p"], lang)}</p><ul class="plain">' + "".join(f"<li>{inline(i, lang)}</li>" for i in t["ask"]) + "</ul>")
    out.append(f'<h2>{e(t["ver_h"])}</h2><p>{inline(t["ver_p"], lang)}</p><pre><code>{e(t["ver_code"])}</code></pre><p>{inline(t["ver_after"], lang)}</p>')
    out.append(f'<h2>{e(t["sm_h"])}</h2><p class="callout">{inline(t["sm_p"], lang)}</p>')
    return "\n".join(out)


# ---------------------------------------------------------------- home body


def home_body(lang):
    t = HOME[lang]
    c = C[lang]
    tiles = "".join(f'<div class="tile"><div class="num">{i}</div><h3>{e(h)}</h3><p>{e(p)}</p></div>' for i, (h, p) in enumerate(c["how"], 1))
    rules = "".join(f'<div class="tile"><h3>{e(c[k + "_h"])}</h3><p>{e(c[k + "_p"])}</p></div>' for k in ("r1", "r2", "r3"))
    has = "".join(f"<li><b>{e(a)}</b> — {e(b)}</li>" for a, b in t["has"])
    nots = "".join(f"<li><b>{e(a)}</b> — {e(b)}</li>" for a, b in t["not"])
    return f"""<div class="hero">
  <div>
    <span class="badge">{e(t["badge"])}</span>
    <h1>{e(t["h1"])}</h1>
    <p class="lead">{e(t["lead"])}</p>
    <div class="cta">
      <a class="btn btn-primary" href="{REPO}">{e(t["cta_main"])}</a>
      <a class="btn" href="{url(lang, "download")}">{e(t["cta_second"])}</a>
    </div>
    <p class="note">{e(t["note"])}</p>
  </div>
  <div class="card" role="img" aria-label="{e(t["card_title"])}: {e(t["a1"])} {e(t["a2"])} {e(t["a3"])}">
    <div class="card-head"><span class="dot"></span><span class="card-title">{e(t["card_title"])}</span></div>
    <p class="path">{e(t["card_path"])}</p>
    <div class="qa"><b>{e(t["q1"])}</b><p>{e(t["a1"])}</p></div>
    <div class="qa"><b>{e(t["q2"])}</b><p>{e(t["a2"])}</p></div>
    <div class="qa"><b>{e(t["q3"])}</b><p>{e(t["a3"])}</p></div>
    <div class="card-actions"><span class="chip chip-main">{e(t["act1"])}</span><span class="chip">{e(t["act2"])}</span></div>
  </div>
</div>

<section>
  <h2>{e(t["s1_h"])}</h2>
  <p class="sub">{e(t["s1_sub"])}</p>
  <div class="grid3">{rules}</div>
</section>

<section id="how">
  <h2>{e(t["how_h"])}</h2>
  <p class="sub">{e(t["how_sub"])}</p>
  <div class="grid3">{tiles}</div>
  <p class="more"><a href="{url(lang, "how-it-works")}">{e(c["more"])}: {e(c["nav"]["how-it-works"].lower())}</a></p>
</section>

<section>
  <h2>{e(t["has_h"])}</h2>
  <ul class="plain">{has}</ul>
  <h2 class="gap">{e(t["not_h"])}</h2>
  <ul class="plain warn">{nots}</ul>
</section>

<section id="privacy">
  <h2>{e(t["priv_h"])}</h2>
  <p class="sub">{e(t["priv_sub"])}</p>
  <p class="more"><a href="{url(lang, "privacy")}">{e(c["more"])}: {e(c["nav"]["privacy"].lower())}</a></p>
</section>

<section id="build">
  <h2>{e(t["build_h"])}</h2>
  <p class="sub">{e(t["build_sub"])}</p>
  <pre><code>{e(BUILD_CMD.format(repo=REPO))}</code></pre>
  <p class="more"><a href="{url(lang, "download")}">{e(c["more"])}: {e(c["nav"]["download"].lower())}</a></p>
</section>"""


# ---------------------------------------------------------------- layout


def layout(lang, slug, title, desc, body):
    c = C[lang]
    other = "en" if lang == "ru" else "ru"
    cur = lambda code: ' aria-current="true"' if code == lang else ""  # noqa: E731
    canon = SITE + url(lang, slug)
    page_attr = ' aria-current="page"'
    nav = "".join(
        f'<a href="{url(lang, s)}"{page_attr if s == slug else ""}>{e(c["nav"][s])}</a>'
        for s in PAGE_ORDER if s)
    foot_pages = "".join(f'<a href="{url(lang, s)}">{e(c["nav"][s])}</a>' for s in PAGE_ORDER if s)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{e(title)}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="ru" href="{SITE}{url("ru", slug)}">
<link rel="alternate" hreflang="en" href="{SITE}{url("en", slug)}">
<link rel="alternate" hreflang="x-default" href="{SITE}{url("en", slug)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">
<meta property="og:locale" content="{"ru_RU" if lang == "ru" else "en_US"}">
<meta property="og:locale:alternate" content="{"en_US" if lang == "ru" else "ru_RU"}">
<meta property="og:site_name" content="AI Antivirus">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<a class="skip" href="#main">{e(c["skip"])}</a>
<div class="wrap">
<header class="top">
  <a class="brand" href="{url(lang, "")}">{LOGO}<span>AI Antivirus</span></a>
  <nav aria-label="{e(c["sections"])}">
    {nav}
    <a class="hide-s" href="{REPO}">{e(c["nav_source"])}</a>
    <span class="lang" role="group" aria-label="Language">
      <a href="{url("ru", slug)}" data-lang="ru" lang="ru" hreflang="ru"{cur("ru")}>Русский</a>
      <a href="{url("en", slug)}" data-lang="en" lang="en" hreflang="en"{cur("en")}>English</a>
    </span>
  </nav>
</header>

<main id="main">
{body}
</main>

<footer>
  <span>© 2026 AI Antivirus Team</span>
  {foot_pages}
  <a href="{REPO}/blob/main/LICENSE">{e(c["foot_license"])}</a>
  <a href="{REPO}">{e(c["foot_source"])}</a>
  <a href="{REPO}/blob/main/CODE_SIGNING_POLICY.md">{e(c["foot_sign"])}</a>
  <a href="{REPO}/issues">{e(c["foot_issue"])}</a>
  <span class="foot-note">{e(c["foot_note"])}</span>
</footer>
</div>
<script src="/assets/site.js"></script>
</body>
</html>
"""


def prose(h1, inner):
    return f'<article class="prose"><h1>{e(h1)}</h1>\n{inner}\n</article>'


def check_parity():
    for name, d in (("how-it-works", HOW), ("privacy", PRIVACY)):
        a = [sig(b) for b in d["ru"]["blocks"]]
        b = [sig(b) for b in d["en"]["blocks"]]
        if a != b:
            raise SystemExit(f"ru/en structure differs on page '{name}'")
    for name, d in (("download", DL), ("home", HOME), ("shared", C)):
        if set(d["ru"]) != set(d["en"]):
            raise SystemExit(f"ru/en keys differ in '{name}': {set(d['ru']) ^ set(d['en'])}")


def bold(html_text):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html_text)


def build_page(lang, slug, rel):
    ctx = {}
    if slug == "":
        d = HOME[lang]
        return layout(lang, slug, d["title"], d["desc"], home_body(lang))
    if slug == "download":
        d = DL[lang]
        return layout(lang, slug, d["title"], d["desc"], prose(d["h1"], download_body(lang, rel)))
    d = {"how-it-works": HOW, "privacy": PRIVACY}[slug][lang]
    inner = bold(render_blocks(d["blocks"], lang, ctx))
    return layout(lang, slug, d["title"], d["desc"], prose(d["h1"], inner))


def build_404():
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>404 — AI Antivirus</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<div class="wrap">
<header class="top">
  <a class="brand" href="/en/">{LOGO}<span>AI Antivirus</span></a>
</header>
<main id="main">
<article class="prose">
  <h1><span lang="en">Page not found</span> · <span lang="ru">Страница не найдена</span></h1>
  <p lang="en">This address does not exist on the site. Go to the home page: <a href="/en/">English</a>.</p>
  <p lang="ru">Такого адреса на сайте нет. Перейдите на главную: <a href="/ru/">по-русски</a>.</p>
</article>
</main>
</div>
</body>
</html>
"""


def build_sitemap():
    urls = []
    for slug in PAGE_ORDER:
        for lang in LANGS:
            alts = "".join(
                f'<xhtml:link rel="alternate" hreflang="{code}" href="{SITE}{url(l, slug)}"/>'
                for code, l in (("ru", "ru"), ("en", "en"), ("x-default", "en")))
            urls.append(f"<url><loc>{SITE}{url(lang, slug)}</loc>{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(urls) + "\n</urlset>\n")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(path.relative_to(ROOT).as_posix(), path.stat().st_size)


def main():
    check_parity()
    rel = load_release()
    print("release:", rel["version"] if rel else "none (no installer yet)")
    for lang in LANGS:
        for slug in PAGE_ORDER:
            write(ROOT / lang / slug / "index.html" if slug else ROOT / lang / "index.html", build_page(lang, slug, rel))
    write(ROOT / "404.html", build_404())
    write(ROOT / "sitemap.xml", build_sitemap())


if __name__ == "__main__":
    main()
