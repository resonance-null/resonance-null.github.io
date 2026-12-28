"""Generate bilingual static research notes and their discovery feeds."""
import html
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs"
SOURCE = ROOT / "design/research"
BASE = "https://resonance-null.github.io"
GIT = "https://github.com/"
AUDIT = GIT + "resonance-null-backend/quantum-audit"
PIN = "e1fb57573a9315facf08a3c370c5b36a2aff78a6"
ROOTLINK = AUDIT + "/blob/" + PIN + "/"
LEAN = GIT + "Timeroot/Lean-QuantumInfo"
OLD = "94d3fdd8458f2b63c6893d66b1dc62ee12263044"
NEW = "9da932b261524065dc0540e5b610be9391b7f5b2"
AER = GIT + "Qiskit/qiskit-aer/issues/"
ARTICLE = {
    "swap": ("Lean · QASM",
        ("The SWAP gate that never swapped", "SWAP, який нічого не міняв"),
        ("The identity passes both the unitarity test and the double swap test. Which inputs expose the difference?",
         "Тотожна операція проходить перевірки на унітарність і подвійний обмін. На яких входах видно різницю?")),
    "norm": ("Qiskit Aer · Python",
        ("One circuit, two different norms", "Одна схема, дві різні норми"),
        ("Two simulation methods gave squared norms of 1 and 2. Renormalizing the second result still gives the wrong answer.",
         "На тих самих трьох кубітах один режим симуляції дав квадрат норми 1, інший — 2. Звідки зайва вага?")),
    "phase": ("Cirq · PennyLane",
        ("When a global phase becomes visible", "Коли глобальну фазу стає видно"),
        ("A harmless sign change on a single gate can flip what you measure on a control qubit. A short Python calculation shows why.",
         "Зміна знака, непомітна на окремому вентилі, може змінити результат на керувальному кубіті. Короткий розрахунок на Python показує, як це працює.")),
    "audit": ("6 × 3",
        ("How we tested six quantum libraries on a PC", "Як ми перевіряли шість квантових бібліотек на ПК"),
        ("What survives a change of representation? Six examples, nine issue reports and nine proposed fixes, with a way to repeat the checks.",
         "Що має зберегтися під час зміни подання? Шість прикладів, дев’ять звітів про помилки й дев’ять запропонованих правок з інструкціями для повторення.")),
}
HUB = (("Quantum software notes", "Квантове ПЗ під лупою"),
       ("Four notes on testing quantum software. Start with a two-qubit swap, change one input and see what the usual tests miss.",
        "Чотири статті про перевірку квантових програм. Почніть з обміну двох кубітів. Змініть один вхід і побачите, що пропускають звичні тести."))
LINKS = {
    'old': f'{LEAN}/blob/{OLD}/QuantumLib/Core/Gates/DSL.lean#L120-L122',
    'fix': f'{LEAN}/pull/40/files', 'pr': LEAN + '/pull/40',
    'math': GIT+'leanprover-community/mathlib4/tree/db584cd6d46c92f209a44c0f1c829460d327499d',
    'code': '/research/code', 'examples': ROOTLINK+'reproduce/examples.py',
    'aersrc': GIT+'Qiskit/qiskit-aer/tree/cb25c0586c2fdbaf62a402d2b7d166b776f4d145',
    'aer': AER+'2556', 'aer2': AER+'2557', 'aer3': AER+'2558',
    'qiskit': GIT+'Qiskit/qiskit/issues/17942', 'cirq': GIT+'quantumlib/Cirq/issues/8706',
    'pl': GIT+'PennyLaneAI/pennylane/pull/10867', 'qt': GIT+'qutip/qutip/pull/3240',
    'grid': ROOTLINK+'reproduce/README.md', 'snapshot': ROOTLINK+'evidence/github.json',
    'csv': ROOTLINK+'evidence/aer.csv',
}
LEAN_CMD = f"""git clone {LEAN}.git swap-test
cd swap-test
git checkout --detach {OLD}
lake build QuantumLib.Core.Gates.Decompositions
lake env lean ../Original.lean
git fetch origin refs/pull/40/head
git checkout --detach {NEW}
lake build QuantumLib.Core.Gates.Decompositions
lake env lean ../Proposed.lean"""
RUN = f"""git clone {AUDIT}.git
cd quantum-audit
git checkout --detach {PIN}
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r reproduce/requirements.txt
python reproduce/examples.py > observed.json
diff -u evidence/observed.json observed.json"""


def pre(code):
    return '<pre tabindex="0"><code>' + html.escape(code.strip()) + '</code></pre>'


def article(key, lang):
    text = (SOURCE / f"{key}.{lang}.html").read_text()
    uk = lang == 'uk'
    cases = [
        ('Qiskit', 'qiskit', 'Розмірності після перетворення змінюють поділ системи.' if uk else 'Recovered dimensions change the subsystem split.'),
        ('Qiskit Aer', 'aer', 'Правильні позиції амплітуд, хибні ваги.' if uk else 'The right positions carry the wrong weights.'),
        ('Cirq', 'cirq', 'Підстановка параметра змінює ймовірність з ½ до 1.' if uk else 'Resolving a parameter changes P(+) from ½ to 1.'),
        ('PennyLane', 'pl', 'Після спрощення змінюється знак середнього X.' if uk else 'Simplifying a rotation flips the sign of the X expectation.'),
        ('QuTiP', 'qt', 'Перевірка збереження сліду може відхилити тотожний канал.' if uk else 'A trace preservation check can reject the identity channel.'),
        ('Lean-QuantumInfo', 'pr', 'SWAP залишає на місці всі амплітуди.' if uk else 'A SWAP leaves all amplitudes in place.'),
    ]
    items = ''.join(f'<li><a href="@{k}">{n}</a> {v}</li>' for n,k,v in cases)
    rows = [('Початкова' if uk else 'Original',512),('#2556',416),('#2557',480),('#2558',128),
            ('Три правки разом' if uk else 'All three changes',0)]
    cap = 'Розбіжності на 768 випадках' if uk else 'Mismatches across 768 cases'
    table = '<table><caption>'+cap+'</caption><tbody>' + ''.join(
        f'<tr><th scope="row">{n}</th><td><span style="width:{v/768*100:.3f}%"></span></td><td>{v}</td></tr>' for n,v in rows) + '</tbody></table>'
    text = (text.replace('@table', table).replace('@cases', '<ul>'+items+'</ul>')
            .replace('@lean', pre(LEAN_CMD)).replace('@replay', pre(RUN))
            .replace('@norm', pre((DOC/'research/code/norm.py').read_text())))
    for tag, target in {**LINKS, 'report':report(lang)}.items():
        text = text.replace('"@'+tag+'"', '"'+target+'"').replace('"@code/', '"/research/code/')
    assert '"@' not in text and 'href="http' in text
    return text


def report(lang):
    return ROOTLINK + ('README.md' if lang == 'uk' else 'README.en.md')


def swap(uk):
    words = ['Вхід', 'Було', 'SWAP', 'Виберіть вхід', 'Різні виходи', 'Однакові виходи'] if uk else [
        'Input', 'Original', 'SWAP', 'Select input', 'Different outputs', 'Same output']
    buttons = ''.join(f'<button type="button" aria-pressed="{str(i==1).lower()}" data-ket="{i}">|{i:02b}⟩</button>' for i in range(4))
    wires = ''
    for i, j in enumerate((0,2,1,3)):
        y, z = 55+43*i, 55+43*j
        wires += f'''<g data-wire="{i}" class="{'lit' if i==1 else ''}">
        <path d="M70 {y}H163 M219 {y}C276 {y} 269 {z} 326 {z}"/>
        <text x="44" y="{y+6}">|{i:02b}⟩</text><text x="191" y="{y+6}">|{i:02b}⟩</text>
        <text x="352" y="{z+6}">|{j:02b}⟩</text></g>'''
    return f'''<div class="experiment" data-signature-moment="distinguish-swap">
    <svg viewBox="0 0 396 215" aria-hidden="true">
    <text x="44" y="19">{words[1]}</text><text x="191" y="19">{words[0]}</text><text x="352" y="19">{words[2]}</text>{wires}</svg>
    <div role="group" aria-label="{words[3]}" hidden>{buttons}</div>
    <output data-same="{words[5]}" data-diff="{words[4]}" aria-live="polite">{words[4]} · {words[1]} |01⟩ · SWAP |10⟩</output></div>'''


def exhibit(key, uk):
    if key in ('','swap'):
        return swap(uk)
    if key == 'norm':
        return f'''<div class="bars"><span>Statevector</span><strong>0.64 + 0.36 = 1</strong><div><i></i><i></i></div>
        <span>MPS</span><strong>1 + 1 = 2</strong><div><i></i><i></i></div>
        <small>{"Сума квадратів модулів" if uk else "Sum of squared magnitudes"}</small></div>'''
    if key == 'phase':
        return f'''<div class="phase" data-signature-moment="relative-phase">
        <div><span>P(+)</span><output aria-live="polite">0.50</output></div>
        <input aria-label="{'Фаза однієї гілки' if uk else 'Phase on one branch'}" type="range" min="0" max="180" value="90" hidden>
        <p>φ = <b>90°</b> · P(+) = (1 + cos φ) / 2</p></div>'''
    return '<div class="facts">' + ''.join(f'<div><b>{n}</b>{t}</div>' for n,t in zip(
        ['06','09','09'], ['бібліотек','звітів про помилки','пропозицій змін'] if uk else ['libraries','issue reports','proposed fixes'])) + '</div>'


def route(key, lang):
    return ('/uk/' if lang == 'uk' else '/') + 'research/' + (key+'/' if key else '')


def render(key, lang):
    uk = lang == 'uk'
    def t(en, ua):
        return ua if uk else en
    alt = t('uk','en')
    home = t('/', '/uk/')
    here = route(key,lang)
    other = route(key,alt)
    idx = route('',lang)
    titles, descriptions = ARTICLE[key][1:] if key else HUB
    title, desc = titles[uk], descriptions[uk]
    card = '/research/cards/' + (key or 'index') + '-' + lang + '.jpg'
    release = AUDIT + '/releases/tag/v1.0.0'
    edition = 'Quantum-software-notes-' + lang.upper() + '.pdf'
    download = AUDIT + '/releases/download/v1.0.0/' + edition
    header = t('Research notes','Дослідницькі нотатки')
    box = exhibit(key,uk)
    if key:
        num = list(ARTICLE).index(key)
        kicker = f'{num+1:02} / 04　·　{ARTICLE[key][0]}'
        nxt = list(ARTICLE)[(num+1)%len(ARTICLE)]
        body = f'''<article class="paper" id="read">{article(key,lang)}
          <aside>{t("OpenAI Codex assisted with investigation, code, testing and writing. Resonance Null carried out this work independently of the library maintainers.",
          "OpenAI Codex допомагав із дослідженням, кодом, перевірками та текстом. Resonance Null проводив цю роботу незалежно від команд бібліотек.")}
          <a data-carry-contact-source href="{home}#contact">{t("Report a correction","Повідомити про неточність")}</a></aside>
          <a class="next" data-carry-contact-source href="{route(nxt,lang)}">{t("Next","Далі")} · {ARTICLE[nxt][1][uk]} →</a></article>'''
        call = f'<a class="action" href="#read">{t("Read the note","Читати статтю")} ↓</a>'
    else:
        kicker = t('Research · Issue 01','Дослідження · Випуск 01')
        parts=[]
        for i,(slug,(area,ts,ds)) in enumerate(ARTICLE.items(),1):
            parts.append(f'''<article><b aria-hidden="true">0{i}</b><div><h2><a href="{route(slug,lang)}" data-carry-contact-source>{ts[uk]}</a></h2>
            <p>{ds[uk]}</p></div><span aria-hidden="true">↗</span></article>''')
        body = f'''<section class="list wrap" aria-label="{header}">{"".join(parts)}</section>
        <aside class="wrap end">{t("Independent research by Resonance Null. OpenAI Codex assisted with the investigation, code, testing and writing.",
        "Незалежне дослідження Resonance Null. OpenAI Codex допомагав з аналізом, кодом, перевірками й текстом.")}
        <a href="{report(lang)}">{t("All 18 submissions on GitHub","Усі 18 звернень на GitHub")}</a></aside>'''
        call = f'<a class="action" data-carry-contact-source href="{route("swap",lang)}">{t("Read the SWAP proof","Переглянути доведення")} →</a>'
    data = {"@context":"https://schema.org","@type":"TechArticle" if key else "CollectionPage",
            "headline":title,"description":desc,"image":BASE+card,"url":BASE+here,"inLanguage":lang,
            "author":{"@type":"Organization","name":"Resonance Null","url":BASE+"/"},"datePublished":"2026-12-28"}
    if key:
        data["isPartOf"]=BASE+idx
        data["citation"] = release
    else:
        data["hasPart"]=[{"@type":"TechArticle","url":BASE+route(k,lang),"headline":v[1][uk]} for k,v in ARTICLE.items()]
    page = f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} · Resonance Null</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{BASE+here}">
  <link rel="alternate" hreflang="en" href="{BASE+route(key,'en')}">
  <link rel="alternate" hreflang="uk" href="{BASE+route(key,'uk')}">
  <link rel="alternate" hreflang="x-default" href="{BASE+route(key,'en')}">
  <link rel="alternate" type="application/rss+xml" href="{idx}feed.xml" title="{header}">
  <link rel="icon" href="/assets/emblem.png">
  <meta name="author" content="Resonance Null">
  <meta property="og:url" content="{BASE+here}">
  <meta property="og:type" content="{'article' if key else 'website'}">
  <meta property="og:locale" content="{t('en_US','uk_UA')}">
  <meta property="og:site_name" content="Resonance Null">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{BASE+card}">
  <meta property="og:image:alt" content="Resonance Null Ø · {title}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:site" content="@Resonance_Null">
  <meta name="twitter:image" content="{BASE+card}">
  <link rel="stylesheet" href="/styles.css">
  <link rel="stylesheet" href="/research/notes.css">
  <script defer src="/assets/contact-source.js"></script>
  <script defer src="/research/notes.js"></script>
  <script type="application/ld+json">{json.dumps(data,ensure_ascii=False)}</script>
</head>
<body>
  <a class="skip" href="#main">{t("Skip to content","До змісту")}</a>
  <header class="masthead"><div class="masthead-inner wrap">
    <a class="brand" href="{home}" data-carry-contact-source>Ø <span>Resonance Null</span></a>
    <nav aria-label="{t('Navigation','Навігація')}"><a href="{idx}" data-carry-contact-source>{t('Research','Статті')}</a>
      <a href="{other}" class="language" lang="{alt}" hreflang="{alt}" data-carry-contact-source>{t('Українська','English')}</a></nav>
  </div></header>
  <main id="main">
    <div class="intro"><div class="spread wrap">
      <div class="headline"><div class="kicker">{kicker}</div><h1>{title}</h1>
      <p>{desc}</p>{call}</div><div class="plate">{box}</div>
    </div></div>
    <div class="by wrap"><span>Resonance Null Ø</span><time datetime="2026-12-28">{t("28 December 2026","28 грудня 2026")}</time>
      <a href="{download}" hreflang="{lang}">PDF ↓</a><a href="{report(lang)}">{t("Evidence","Дані")} ↗</a></div>
    {body}
    <section class="kit wrap" aria-labelledby="kit-title">
      <div><h2 id="kit-title">{t("Keep a copy","Зберегти випуск")}</h2>
      <p>{t("Four pages with the diagrams, tested revisions and 18 upstream links. The kit includes a short offline experiment in Python.",
          "Чотири сторінки зі схемами, версіями й посиланнями на 18 звернень. В архіві є короткий експеримент на Python, який працює без мережі.")}</p></div>
      <div><a href="{download}">{t("Download the report","Завантажити звіт")} · PDF ↓</a>
      <a href="{release}">{t("Code, data and citation","Код, дані й цитування")} · v1.0.0 ↗</a></div>
    </section>
  </main>
  <footer class="wrap notesfoot"><a data-carry-contact-source href="{idx}">{header}</a>
  <a href="{idx}feed.xml">RSS</a><a href="{home}#contact" data-carry-contact-source>{t("Contact","Контакт")}</a></footer>
</body></html>
'''
    out = DOC/here.strip('/')
    out.mkdir(parents=True,exist_ok=True)
    (out/'index.html').write_text(page)


def build():
    for lang in ['en','uk']:
        root = ET.Element('rss', version="2.0")
        ch = ET.SubElement(root,'channel')
        def put(el, tag, text):
            ET.SubElement(el,tag).text = text
        uk = lang=='uk'
        put(ch,'title','Resonance Null Ø · '+HUB[0][uk])
        put(ch,'link',BASE+route('',lang))
        put(ch,'description',HUB[1][uk])
        put(ch,'language',lang)
        render('',lang)
        for key,(_,titles,ds) in ARTICLE.items():
            render(key,lang)
            item = ET.SubElement(ch,'item')
            put(item,'title',titles[uk])
            put(item,'description',ds[uk])
            for k in ('link','guid'):
                put(item,k,BASE+route(key,lang))
            put(item,'pubDate','Mon, 28 Dec 2026 05:30:00 GMT')
        ET.indent(root)
        ET.ElementTree(root).write(DOC/route('',lang).strip('/')/'feed.xml',encoding="utf-8",xml_declaration=True)


if __name__ == '__main__':
    build()
