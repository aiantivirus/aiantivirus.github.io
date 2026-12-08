"""Собирает /ru/index.html и /en/index.html из одного шаблона и двух словарей. Запуск: python build.py"""
import html
from pathlib import Path

ROOT = Path(__file__).parent
SITE = "https://aiantivirus.github.io"
REPO = "https://github.com/aiantivirus/ai-antivirus"
VERSION = "0.2.17 beta"

T = {
    "ru": {
        "title": "AI Antivirus — антивирус, который объясняет",
        "desc": "Домашний антивирус с ИИ для Windows 10 и 11. На каждую находку отвечает простыми словами: что произошло, насколько это плохо и что сделать.",
        "nav_how": "Как устроено", "nav_privacy": "Данные", "nav_source": "Исходный код",
        "badge": "Бета " + VERSION + " · открытый исходный код",
        "h1": "Антивирус, который объясняет",
        "lead": "Обычный антивирус говорит «опасно» или «не опасно». AI Antivirus отвечает на три вопроса: что произошло, насколько это плохо и что сделать. Простыми словами и с кнопкой под ответом.",
        "cta_main": "Исходный код на GitHub", "cta_second": "Как устроено",
        "note": "Установщика одним файлом пока нет: мы готовим подписанный выпуск. Сегодня программу можно собрать из исходников. Чтобы не пропустить выпуск, нажмите Watch → Releases в репозитории.",
        "card_title": "Подозрительный файл в «Загрузках»",
        "card_path": r"C:\Users\you\Downloads\invoice_2026.pdf.exe",
        "q1": "Что произошло", "a1": "Браузер скачал программу, которая притворяется документом PDF: у файла двойное расширение.",
        "q2": "Насколько это плохо", "a2": "Риск 8 из 10. Так обычно прячут вредоносные программы. Файл не запускался.",
        "q3": "Что сделать", "a3": "Отправить в карантин. Если это окажется ошибкой, файл вернётся на место одной кнопкой.",
        "act1": "В карантин", "act2": "Оставить",
        "s1_h": "Три правила, которые не меняются",
        "s1_sub": "Программа с правами системы должна быть предсказуемой. Эти правила зашиты в архитектуру, а не в настройки.",
        "r1_h": "Ничего не удаляется без вас", "r1_p": "Автоматика делает только обратимое: карантин. Удалить файл насовсем может только человек.",
        "r2_h": "У модели нет рук", "r2_p": "ИИ читает выжимку находки и отвечает текстом. Действует обычный код по своим правилам. Модель может поднять тревогу, но не может её снять.",
        "r3_h": "Данные остаются у вас", "r3_p": "Программа ничего не отправляет наружу без вашего разрешения. Разбор находки моделью включается и выключается вами.",
        "how_h": "Как устроено",
        "how_sub": "Две программы с разными правами. Та, что видит всё, ничего не трогает. Та, что действует, работает с вашими правами и по вашему нажатию.",
        "how": [
            ("Служба наблюдает", "Работает от имени системы с загрузки компьютера. Видит новые файлы, запуски программ, скрипты PowerShell и новые записи автозагрузки. Только записывает."),
            ("Окно показывает и действует", "Показывает находку, объясняет её и предлагает действие: карантин, возврат, завершение процесса. Всё с правами обычного пользователя."),
            ("Windows подтверждает", "Всё, что требует прав администратора, делает короткий отдельный процесс после запроса Windows. Ослабить защиту без этого запроса нельзя."),
        ],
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
        "foot_license": "Лицензия GPL-3.0", "foot_source": "Исходный код", "foot_sign": "Политика подписи", "foot_issue": "Сообщить об ошибке",
        "foot_note": "AI Antivirus — независимый открытый проект. Он не связан с Microsoft и не заменяет Защитник Windows.",
    },
    "en": {
        "title": "AI Antivirus — the antivirus that explains",
        "desc": "A home antivirus with AI for Windows 10 and 11. For every finding it says in plain words what happened, how bad it is and what to do.",
        "nav_how": "How it works", "nav_privacy": "Your data", "nav_source": "Source code",
        "badge": "Beta " + VERSION + " · open source",
        "h1": "The antivirus that explains",
        "lead": "A regular antivirus says “dangerous” or “not dangerous”. AI Antivirus answers three questions: what happened, how bad it is, and what to do. In plain words, with a button under the answer.",
        "cta_main": "Source code on GitHub", "cta_second": "How it works",
        "note": "There is no one-file installer yet: a signed release is in the works. Today you can build the program from source. To catch the release, click Watch → Releases in the repository.",
        "card_title": "Suspicious file in Downloads",
        "card_path": r"C:\Users\you\Downloads\invoice_2026.pdf.exe",
        "q1": "What happened", "a1": "Your browser downloaded a program that pretends to be a PDF document: the file has a double extension.",
        "q2": "How bad it is", "a2": "Risk 8 of 10. This is a common way to hide malware. The file has not been run.",
        "q3": "What to do", "a3": "Move it to quarantine. If that turns out to be a mistake, one button puts the file back.",
        "act1": "Quarantine", "act2": "Keep",
        "s1_h": "Three rules that do not change",
        "s1_sub": "A program with system rights has to be predictable. These rules are built into the architecture, not into the settings.",
        "r1_h": "Nothing is deleted without you", "r1_p": "Automation only does what can be undone: quarantine. Only a person can delete a file for good.",
        "r2_h": "The model has no hands", "r2_p": "The AI reads a digest of the finding and answers with text. Ordinary code acts, by its own rules. The model can raise an alarm, but it cannot dismiss one.",
        "r3_h": "Your data stays with you", "r3_p": "The program sends nothing out without your permission. You turn AI analysis of findings on and off.",
        "how_h": "How it works",
        "how_sub": "Two programs with different rights. The one that sees everything touches nothing. The one that acts runs with your rights, when you click.",
        "how": [
            ("The service watches", "It runs as the system from boot. It sees new files, program starts, PowerShell scripts and new autorun entries. It only records."),
            ("The window shows and acts", "It shows a finding, explains it and offers an action: quarantine, restore, stop a process. All with ordinary user rights."),
            ("Windows confirms", "Anything that needs administrator rights is done by a short separate process after a Windows prompt. Protection cannot be weakened without that prompt."),
        ],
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
        "foot_license": "GPL-3.0 license", "foot_source": "Source code", "foot_sign": "Code signing policy", "foot_issue": "Report a problem",
        "foot_note": "AI Antivirus is an independent open-source project. It is not affiliated with Microsoft and does not replace Microsoft Defender.",
    },
}

LOGO = ('<svg viewBox="0 0 64 64" aria-hidden="true"><rect x="2" y="2" width="60" height="60" rx="14" fill="#101b33" stroke="#24365a" stroke-width="2"/>'
        '<path d="M32 11l18 7v15c0 10.5-7.6 17.6-18 21-10.4-3.4-18-10.5-18-21V18z" fill="none" stroke="#3b82f6" stroke-width="3.5" stroke-linejoin="round"/>'
        '<path d="M24 32l6 6 11-12" fill="none" stroke="#3ecf8e" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg>')

BUILD_CMD = """git clone {repo}.git
cd ai-antivirus
python -m unittest discover -s tests
powershell -NoProfile -ExecutionPolicy Bypass -File build.ps1"""


def e(s):
    return html.escape(s, quote=True)


def page(lang):
    t = T[lang]
    other = "en" if lang == "ru" else "ru"
    tiles = "".join(f'<div class="tile"><div class="num">{i}</div><h3>{e(h)}</h3><p>{e(p)}</p></div>' for i, (h, p) in enumerate(t["how"], 1))
    rules = "".join(f'<div class="tile"><h3>{e(t[k + "_h"])}</h3><p>{e(t[k + "_p"])}</p></div>' for k in ("r1", "r2", "r3"))
    has = "".join(f"<li><b>{e(a)}</b> — {e(b)}</li>" for a, b in t["has"])
    nots = "".join(f"<li><b>{e(a)}</b> — {e(b)}</li>" for a, b in t["not"])
    cur = lambda code: ' aria-current="true"' if code == lang else ""  # noqa: E731
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{e(t["title"])}</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{e(t["desc"])}">
<link rel="canonical" href="{SITE}/{lang}/">
<link rel="alternate" hreflang="ru" href="{SITE}/ru/">
<link rel="alternate" hreflang="en" href="{SITE}/en/">
<link rel="alternate" hreflang="x-default" href="{SITE}/en/">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["desc"])}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE}/{lang}/">
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
<div class="wrap">
<header class="top">
  <a class="brand" href="/{lang}/">{LOGO}<span>AI Antivirus</span></a>
  <nav aria-label="{'Разделы' if lang == 'ru' else 'Sections'}">
    <a class="hide-s" href="#how">{e(t["nav_how"])}</a>
    <a class="hide-s" href="#privacy">{e(t["nav_privacy"])}</a>
    <a class="hide-s" href="{REPO}">{e(t["nav_source"])}</a>
    <span class="lang" role="group" aria-label="Language">
      <a href="/ru/" data-lang="ru" lang="ru" hreflang="ru"{cur("ru")}>Русский</a>
      <a href="/en/" data-lang="en" lang="en" hreflang="en"{cur("en")}>English</a>
    </span>
  </nav>
</header>

<main>
<div class="hero">
  <div>
    <span class="badge">{e(t["badge"])}</span>
    <h1>{e(t["h1"])}</h1>
    <p class="lead">{e(t["lead"])}</p>
    <div class="cta">
      <a class="btn btn-primary" href="{REPO}">{e(t["cta_main"])}</a>
      <a class="btn" href="#how">{e(t["cta_second"])}</a>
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
</section>

<section>
  <h2>{e(t["has_h"])}</h2>
  <ul class="plain">{has}</ul>
  <h2 style="margin-top:40px">{e(t["not_h"])}</h2>
  <ul class="plain warn">{nots}</ul>
</section>

<section id="privacy">
  <h2>{e(t["priv_h"])}</h2>
  <p class="sub">{e(t["priv_sub"])}</p>
</section>

<section id="build">
  <h2>{e(t["build_h"])}</h2>
  <p class="sub">{e(t["build_sub"])}</p>
  <pre><code>{e(BUILD_CMD.format(repo=REPO))}</code></pre>
</section>
</main>

<footer>
  <span>© 2026 AI Antivirus Team</span>
  <a href="{REPO}/blob/main/LICENSE">{e(t["foot_license"])}</a>
  <a href="{REPO}">{e(t["foot_source"])}</a>
  <a href="{REPO}/blob/main/CODE_SIGNING_POLICY.md">{e(t["foot_sign"])}</a>
  <a href="{REPO}/issues">{e(t["foot_issue"])}</a>
  <span style="flex-basis:100%">{e(t["foot_note"])}</span>
</footer>
</div>
<script src="/assets/site.js"></script>
</body>
</html>
"""


for lang in T:
    out = ROOT / lang / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page(lang), encoding="utf-8", newline="\n")
    print(out.relative_to(ROOT), out.stat().st_size)
