"""Self-contained, offline HTML and inline SVG report (no dependencies)."""
from __future__ import annotations

from html import escape
from math import ceil, floor, log10


# Okabe–Ito categorical palette; outlines separate adjacent stacked segments.
PALETTE = ("#0072B2", "#E69F00", "#009E73", "#CC79A7", "#D55E00", "#56B4E9", "#F0E442")
# Weight groups of new concepts: darker = heavier idea.
WEIGHT_GROUPS = ((3, "большие идеи (вес 3)", "#005A91"), (2, "конструкции (вес 2)", "#3D9BD6"),
                 (1, "синтаксис (вес 1)", "#A9D4F0"))
MATRIX_COLORS = {"Введение": "#005A91", "Повторение": "#A9D4F0"}
COMPONENT_LABELS = {
    "csharp_load": "Новые понятия C#",
    "unity_load": "Новые понятия Unity",
    "code_lines": "Строки кода",
    "max_code_block_lines": "Самый большой блок",
    "practice_steps": "Шаги практики",
    "prose_words": "Объём текста",
    "avg_sentence_words": "Длина предложений",
}


def display(value: object) -> str:
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.2f}".rstrip("0").rstrip(".")
    return str(value)


def e(value: object) -> str:
    return escape(display(value), quote=True)


def table(headers: list[str], rows: list[list], wrap: bool = False) -> str:
    body = "".join("<tr>" + "".join(f"<td>{e(v)}</td>" for v in row) + "</tr>" for row in rows)
    if not rows:
        body = f'<tr><td colspan="{len(headers)}">Нет находок.</td></tr>'
    return (
        f'<div class="table-wrap{" concept-table" if wrap else ""}" tabindex="0"><table><thead><tr>'
        + "".join(f'<th scope="col">{e(h)}</th>' for h in headers)
        + "</tr></thead><tbody>" + body + "</tbody></table></div>"
    )


def legend(items: list[tuple[str, str]]) -> str:
    return '<ul class="legend">' + "".join(
        f'<li><span class="swatch" style="background:{color}"></span>{e(label)}</li>'
        for label, color in items
    ) + "</ul>"


def chart(rows: list[dict], key: str, title: str, unit: str, colors: dict,
          reference: float | None = None, stacked: bool = False, compact: bool = False) -> str:
    """The SVG always scales to the figure width, so every lesson stays visible."""
    width = max(560, len(rows) * 26 + 80)
    height, bottom = (235, 155) if compact else (370, 278)
    left, top = 55, 42
    plot_height = bottom - top
    bar_width = (width - left - 25) / max(len(rows), 1)
    def value(row):
        if stacked:
            return sum(row["difficulty_components"].values())
        return row[key] or 0
    max_value = max([value(r) for r in rows] + [reference or 0, 1])
    if key == "difficulty":
        step, axis_max = 25, 100
    else:
        rough_step = max_value / 5
        power = 10 ** floor(log10(rough_step))
        step = max(1, next(s for s in (1, 2, 5, 10) if s >= rough_step / power) * power)
        axis_max = ceil(max_value / step) * step
    def y(v):
        return bottom - v / axis_max * plot_height
    svg = [
        f'<svg role="img" aria-label="{e(title)}" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}">',
        f"<title>{e(title)}</title>",
        f'<text x="12" y="20" class="axis-title">{e(unit)}</text>',
    ]
    for tick in range(round(axis_max / step) + 1):
        amount = step * tick
        yy = y(amount)
        svg.append(f'<line class="grid" x1="{left}" y1="{yy:.2f}" x2="{width - 20}" y2="{yy:.2f}"/>')
        svg.append(f'<text class="tick" x="{left - 8}" y="{yy + 4:.2f}" text-anchor="end">{e(amount)}</text>')
    for index, row in enumerate(rows):
        x = left + index * bar_width + bar_width * 0.18
        bw = bar_width * 0.64
        total = value(row)
        tooltip_value = (round(row[key]) if key == "difficulty" and row[key] is not None
                         else row[key] if not stacked else total)
        tooltip = row["lesson"] + ": " + display(tooltip_value)
        if key in {"new_concept_load", "unity_load"}:
            concepts = row["new_concepts" if key == "new_concept_load" else "new_unity_concepts"]
            tooltip += f"\nКоличество: {len(concepts)}; нагрузка: {total}\n"
            tooltip += "\n".join(f'{c["label"]} ({c["weight"]})' for c in concepts) or "Нет новых понятий"
        elif key == "reinforced_concepts_count":
            tooltip += "\n" + ("\n".join(c["label"] for c in row["reinforced_concepts"])
                                or "Нет повторения")
        svg.append(f'<g><title>{e(tooltip)}</title>')
        if key in {"new_concept_load", "unity_load"}:
            cumulative = 0
            for weight, _, fill in WEIGHT_GROUPS:
                amount = sum(c["weight"] for c in concepts if c["weight"] == weight)
                if amount:
                    cumulative += amount
                    svg.append(
                        f'<rect class="bar" x="{x:.2f}" y="{y(cumulative):.2f}" width="{bw:.2f}" '
                        f'height="{amount / axis_max * plot_height:.2f}" fill="{fill}"/>'
                    )
        elif stacked:
            cumulative = 0
            for n, component in enumerate(COMPONENT_LABELS):
                amount = row["difficulty_components"][component]
                cumulative += amount
                svg.append(
                    f'<rect class="bar" x="{x:.2f}" y="{y(cumulative):.2f}" width="{bw:.2f}" '
                    f'height="{amount / axis_max * plot_height:.2f}" fill="{PALETTE[n]}"/>'
                )
        else:
            svg.append(
                f'<rect class="bar" x="{x:.2f}" y="{y(total):.2f}" width="{bw:.2f}" '
                f'height="{total / axis_max * plot_height:.2f}" fill="{colors[row["module"]]}"/>'
            )
        label = ("—" if row[key] is None else f"{total:.0f}"
                 if key != "reading_minutes" else f"{total:.1f}")
        svg.append(f'<text class="value" x="{x + bw / 2:.2f}" y="{y(total) - 7:.2f}" text-anchor="middle">{label}</text>')
        module, lesson = row["lesson"].split("/", 1)
        svg.append(
            f'<rect x="{x:.2f}" y="{bottom + 7}" width="{bw:.2f}" height="4" fill="{colors[row["module"]]}"/>'
            f'<text class="lesson-label" x="{x + bw / 2:.2f}" y="{bottom + 26}" text-anchor="middle">'
            f'<tspan x="{x + bw / 2:.2f}">{e(module)}</tspan>'
            f'<tspan x="{x + bw / 2:.2f}" dy="15">{e(lesson)}</tspan></text></g>'
        )
    if reference is not None:
        yy = y(reference)
        svg.extend([
            f'<line class="reference" x1="{left}" y1="{yy:.2f}" x2="{width - 20}" y2="{yy:.2f}"/>',
            f'<text class="reference-label" x="{width - 24}" y="{height - 12}" text-anchor="end">Максимум m4: {reference:.0f}</text>',
        ])
    svg.append(f'<text class="axis-title" x="{width / 2}" y="{height - 12}" text-anchor="middle">Уроки в порядке курса →</text></svg>')
    return '<figure><figcaption>' + e(title) + '</figcaption><div class="chart-scroll" tabindex="0">' + "".join(svg) + "</div></figure>"


def repetition_matrix(data: dict) -> str:
    lessons = data["course_lessons"]
    order = {lesson: index for index, lesson in enumerate(lessons)}
    concepts = sorted(
        (c for c in data["concept_timeline"] if c["category"] == "csharp"
         and c["first_introduced"] and c["first_introduced"]["lesson"] in order),
        key=lambda c: (order[c["first_introduced"]["lesson"]], c["first_introduced"]["line"]),
    )
    if not concepts:
        return "<p>Нет введённых понятий C#.</p>"
    headers = '<th scope="col">Понятие</th>' + "".join(
        f'<th scope="col">{e(lesson)}</th>' for lesson in lessons)
    rows = []
    for concept in concepts:
        introduced = concept["first_introduced"]["lesson"]
        statuses = dict.fromkeys(concept["reuse_lessons"], "Повторение")
        statuses[introduced] = "Введение"
        cells = []
        for lesson in lessons:
            status = statuses.get(lesson)
            cells.append(f'<td style="background:{MATRIX_COLORS[status]}" '
                         f'title="{status}" aria-label="{status}"></td>' if status else "<td></td>")
        rows.append(f'<tr><th scope="row">{e(concept["label"])}</th>' + "".join(cells) + "</tr>")
    return (
        legend(list(MATRIX_COLORS.items()))
        + '<div class="table-wrap repetition-matrix" tabindex="0">'
        + '<table aria-label="Матрица повторения понятий C#"><thead><tr>' + headers
        + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>"
    )


CSS = """
:root { color-scheme:light dark; --bg:#f4f6fa; --panel:#fff; --fg:#17212f;
 --muted:#46576b; --border:#c1cbd8; --grid:#dce2eb; --accent:#005a91; }
@media(prefers-color-scheme:dark) {
 :root { --bg:#111820; --panel:#1b2633; --fg:#f0f3f8; --muted:#c0ccda;
 --border:#536477; --grid:#394a5c; --accent:#8bd1ff; }
}
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--fg);
 font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif; overflow-wrap:anywhere; }
main { max-width:1600px; margin:auto; padding:24px; min-width:0; }
h1 { font-size:clamp(1.5rem,4vw,2.4rem); line-height:1.2; }
h2 { font-size:1.35rem; margin-top:2rem; }
h3 { font-size:1.1rem; }
p { max-width:95ch; }
.muted, small { color:var(--muted); }
.cards { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; }
.card, section, details, figure { background:var(--panel); border:1px solid var(--border);
 border-radius:10px; padding:16px; min-width:0; }
.card strong { display:block; font-size:1.8rem; }
section { margin:16px 0; }
figure { margin:16px 0; padding:12px 0; }
figcaption { font-weight:650; padding:0 16px 10px; }
.chart-scroll, .table-wrap { overflow-x:auto; max-width:100%; min-width:0; }
.chart-scroll { height:auto; overflow:hidden; }
.chart-scroll:focus, .table-wrap:focus { outline:2px solid var(--accent); outline-offset:2px; }
.chart-scroll > svg { display:block; width:100%; max-width:1100px; height:auto!important; margin-inline:auto; }
svg text { fill:var(--fg); font-family:inherit; font-size:12px; }
svg .value { font-size:12px; font-weight:650; }
svg .lesson-label { font-size:11px; }
svg .grid { stroke:var(--grid); stroke-width:1; }
svg .bar { stroke:var(--fg); stroke-opacity:.35; stroke-width:.7; }
svg .reference { stroke:var(--fg); stroke-width:2; stroke-dasharray:7 5; }
svg .reference-label { paint-order:stroke; stroke:var(--panel); stroke-width:4; font-weight:650; }
.legend { list-style:none; padding:0; display:flex; flex-wrap:wrap; gap:8px 18px; }
.legend li { display:flex; align-items:center; gap:7px; }
.swatch { display:inline-block; width:15px; height:15px; border:1px solid var(--muted); flex:none; }
table { border-collapse:collapse; width:100%; font-size:.9rem; }
th,td { text-align:left; padding:9px 12px; border-bottom:1px solid var(--border); white-space:nowrap; }
th { font-weight:650; }
.concept-table table { min-width:1050px; }
.concept-table td { white-space:normal; min-width:130px; max-width:360px; vertical-align:top; }
.repetition-matrix th, .repetition-matrix td { padding:5px 8px; }
.repetition-matrix td { border:1px solid var(--border); }
.repetition-matrix th:first-child { position:sticky; left:0; background:var(--panel);
 min-width:clamp(8rem,40vw,17rem); max-width:17rem; white-space:normal;
 box-shadow:1px 0 var(--border); }
details { margin:10px 0; }
summary { cursor:pointer; font-weight:650; }
li { margin:5px 0; }
code { font-family:ui-monospace,Consolas,monospace; }
@media(max-width:600px) {
 main { padding:12px; }
 section, details { padding:12px; }
 .cards { grid-template-columns:repeat(2,minmax(0,1fr)); }
 .card { padding:10px; font-size:.9rem; }
}
"""


def render_html(data: dict) -> str:
    rows = data["lessons"]
    colors = {module["Module"]: PALETTE[i % len(PALETTE)]
              for i, module in enumerate(data["modules"])}
    cards = {
        "lessons": "Уроки", "modules": "Модули", "contains_mismatches": "Несовпадения contains",
        "rule_errors": "Ошибки правил", "ceiling_violations": "Превышения m4",
        "unexplained_concepts": "Понятия без объяснения",
    }
    out = [
        '<!doctype html><html lang="ru"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Анализ сложности уроков Unity</title><style>" + CSS + "</style></head><body><main>",
        "<h1>Сложность уроков Unity</h1>",
        '<div class="cards">' + "".join(
            f'<div class="card"><strong>{e(data["summary"][key])}</strong>{label}</div>'
            for key, label in cards.items()
        ) + "</div>",
        "<p>Сложность — сумма взвешенных компонентов: "
        + "; ".join(f"{e(COMPONENT_LABELS[k])} {v}%" for k, v in data["difficulty"]["weights"].items())
        + ". Каждый компонент делится на его максимум среди уроков m4 и ограничивается 1,5. "
        "Итог ограничен 100; сумма до ограничения также сохранена в JSON. "
        "100 соответствует максимуму m4 по каждому компоненту. Пунктир — максимум итоговой сложности m4. "
        "Нагрузка понятиями — сумма весов: 1 — небольшой синтаксис, 2 — обычная конструкция/API, "
        "3 — крупная программная идея. Основной вклад даёт C#, Unity учитывается отдельно.</p>",
        "<p>Понятие считается новым в уроке, где его впервые вводят. "
        "В каждом следующем уроке употребление в коде или упоминание в тексте даёт одно повторение "
        "этого понятия. В сложность входит только нагрузка новыми понятиями.</p>",
        '<p class="muted">Сложность нормируется по урокам модуля 4 всего курса. '
        f'Порядок уроков: {e(data["order_source"])}. База: {e(", ".join(data["difficulty"]["reference_lessons"]))}. '
        "Если максимум компонента равен нулю, нулевое значение даёт 0, положительное — 1,5. "
        "Широкие таблицы прокручиваются внутри своих областей на узком экране.</p>",
        legend([(module, color) for module, color in colors.items()]),
        chart(rows, "difficulty", "Сложность каждого урока", "Сложность, баллы (0–100)", colors,
              data["difficulty"]["m4_maxima"]["difficulty"]),
        chart(rows, "difficulty_raw", "Вклад компонентов в сложность", "Взвешенные баллы до ограничения 100", colors, stacked=True),
        legend([(label, PALETTE[i]) for i, label in enumerate(COMPONENT_LABELS.values())]),
        chart(rows, "unity_load", "Новые понятия Unity (второстепенные)", "Сумма весов новых понятий Unity", colors),
        legend([(label, fill) for _, label, fill in WEIGHT_GROUPS]),
        chart(rows, "code_lines", "Объём C# кода", "Непустые строки", colors),
        chart(rows, "reading_minutes", "Время чтения текста", "Минуты при 130 слов/мин", colors),
        "<h2>Новое и повторение по урокам</h2>",
        chart(rows, "new_concept_load", "Новые понятия C#: нагрузка по весам",
              "Сумма весов новых понятий C#", colors, compact=True),
        legend([(label, fill) for _, label, fill in WEIGHT_GROUPS]),
        chart(rows, "reinforced_concepts_count", "Повторение понятий C#",
              "Количество повторённых понятий C#", colors, compact=True),
        "<h2>Сводка модулей</h2>",
    ]
    columns = [
        "Module", "Lessons", "AvgSlides", "AvgQuiz", "AvgCheck", "AvgSteps", "AvgExplain",
        "AvgQuizNoExplain", "AvgCodeLines", "AvgScore", "WeakLessons",
        "avg_difficulty", "max_difficulty", "total_new_concepts",
        "total_new_concept_load", "total_new_unity_concepts", "unity_load",
    ]
    out.append(table(columns, [[round(m[c]) if c in {"avg_difficulty", "max_difficulty"}
                               and m[c] is not None else m[c] for c in columns]
                              for m in data["modules"]]))
    def concepts(items):
        return "; ".join(f'{c["label"]} ({c["weight"]})' for c in items) or "—"
    out.extend([
        "<h2>C#: новые и используемые понятия, заявленные темы</h2>",
        "<p>Ключевые слова шаблонного скрипта не вводят программные идеи. "
        "Класс и экземпляр, инкапсуляция, владелец состояния, ссылки и другие идеи "
        "вводятся там, где их объясняет раздел «Теория» и его слайды. "
        "Повторение известной идеи показано в используемых понятиях и не увеличивает новую нагрузку.</p>",
        table(["Урок", "Новых C#", "Нагрузка C#", "Сложность", "Новые C# (вес)",
               "Повторено C#", "Повторённые C#", "Используемые C# (вес)", "Заявленные темы U2"],
              [[r["lesson"], r["new_concepts_count"], r["new_concept_load"],
                round(r["difficulty"]) if r["difficulty"] is not None else None,
                concepts(r["new_concepts"]), r["reinforced_concepts_count"],
                concepts(r["reinforced_concepts"]), concepts(r["detected_csharp_concepts"]),
                "; ".join(r["declared_topics"]) if r["declared_topics_available"] else "Строка U2 отсутствует"]
               for r in rows], wrap=True),
        "<h2>Unity: новые и используемые понятия</h2>",
        table(["Урок", "Новых Unity", "Нагрузка Unity", "Новые Unity (вес)",
               "Повторено Unity", "Повторённые Unity", "Используемые Unity (вес)"],
              [[r["lesson"], r["new_unity_concepts_count"], r["unity_load"],
                concepts(r["new_unity_concepts"]), r["reinforced_unity_concepts_count"],
                concepts(r["reinforced_unity_concepts"]), concepts(r["detected_unity_concepts"])]
               for r in rows], wrap=True),
        "<h2>Матрица повторения C# всего курса</h2>",
        repetition_matrix(data),
        "<h2>Понятия без повторения</h2>",
        "<p>Понятия C# из модулей 2–5, которые не встречаются в следующих уроках. "
        "Последний урок курса исключён из этой проверки.</p>",
        table(["Урок введения", "Понятие"],
              [[c["lesson"], c["label"]] for c in data["concepts_without_repetition"]]),
        "<h2>Сопоставление с заявленными темами</h2>",
        f'<p class="muted">Источник: {e(data["declared_topics_source"])}. '
        "Это лексическое сопоставление; темы игрового дизайна могут не иметь отдельного понятия в каталоге. "
        "При отсутствии файла или строки диагностика пропускается.</p>",
        table(["Урок", "Заявлено, но нет обнаруженного понятия", "Обнаружено в C#, но не заявлено"],
              [[r["lesson"], "; ".join(r["declared_topics_without_detected_concept"]) or "—",
                concepts(r["detected_csharp_not_declared"])] for r in rows], wrap=True),
    ])
    out.extend([
        "<h2>Превышения потолка m4</h2>",
        table(["Урок", "Метрика", "Значение", "Максимум m4"],
              [[v["lesson"], v["metric"],
                round(v["value"]) if v["metric"] == "difficulty" else v["value"],
                round(v["m4_max"]) if v["metric"] == "difficulty" else v["m4_max"]]
               for v in data["ceiling_violations"]]),
        "<h2>Понятия без своевременного объяснения</h2>",
        "<p>Название понятия должно встретиться в тексте текущего урока до первого использования "
        "или не позже трёх следующих слайдов, либо в любом предыдущем уроке. "
        "Также подходит текст непосредственно после первого блока кода на том же слайде, "
        "до следующего блока или границы слайда, даже без повторения названия. "
        "Понятие, впервые встреченное в тексте или практике, уже считается объяснённым. "
        "Это поиск по словарю маркеров, а не оценка качества объяснения. "
        "Номера строк относятся к Markdown. Комментарии и содержимое строк C# не считаются использованием.</p>",
        table(["Урок", "Понятие", "Первая строка кода"],
              [[f["lesson"], f["label"], f["first_code_line"]] for f in data["unexplained_concepts"]]),
        "<h2>Хронология понятий всего курса</h2>",
    ])
    def location(value):
        return f'{value["lesson"]}, строка {value["line"]}' if value else None
    out.append(table(["Понятие", "Категория", "Вес", "Введение", "Первый код", "Первое объяснение",
                      "Повторений", "Последнее повторение", "Уроки повторения"],
                     [[c["label"], c["category"], c["weight"], location(c["first_introduced"]),
                       location(c["first_use"]), location(c["first_explained"]), c["reuse_count"],
                       c["last_reuse_lesson"], ", ".join(c["reuse_lessons"]) or "—"]
                      for c in data["concept_timeline"]], wrap=True))
    out.extend([
        "<h2>Не используются в курсе</h2>",
        "<p>Кодовые конструкции без использования в коде вынесены отдельно. "
        "Понятия редактора и программные идеи могут вводиться только текстом и практикой.</p>",
        table(["Понятие", "Категория", "Вес"],
              [[c["label"], c["category"], c["weight"]] for c in data["not_used_concepts"]]),
    ])
    out.append("<h2>Существующие замечания по урокам</h2>")
    fields = {
        "issues": "Ошибки и пороговые проверки",
        "quiz_notes": "Пояснения квизов", "check_notes": "Проверки contains",
        "repeat_notes": "Всегда зелёные проверки (мягкое предупреждение)",
        "rule_notes": "Синтаксис правил",
        "chunk_notes": "Нагрузка кодом (мягкое предупреждение)",
    }
    for row in rows:
        notes = [f"<li><strong>{e(label)}:</strong> {e(row['existing'][key])}</li>"
                 for key, label in fields.items() if row["existing"][key]]
        out.append(f'<details><summary>{e(row["lesson"])} · score {row["existing"]["score"]} · '
                   f'{len(notes)} категорий замечаний</summary>'
                   + ("<ul>" + "".join(notes) + "</ul>" if notes else "<p>Замечаний нет.</p>")
                   + "</details>")
    if data["global_issues"]:
        out.append("<h3>Глобальные ошибки</h3><ul>"
                   + "".join(f"<li>{e(issue)}</li>" for issue in data["global_issues"]) + "</ul>")
    out.append(
        "<p class=\"muted\">Текст измеряется вне всех ограждённых блоков, включая YAML квизов. "
        "Заголовки, списки и встроенный код входят в текст. Слова — последовательности букв/цифр "
        "с внутренним дефисом или апострофом. Предложения разделяются конечной пунктуацией, "
        "абзацами, заголовками и пунктами списка; длинное предложение — больше 25 слов. "
        "Строки кода включают непустые комментарии, как в существующем анализаторе. "
        "Проверка близости объяснения использует допуск 3 слайда; она не доказывает, "
        "что теория стоит непосредственно перед каждым практическим шагом.</p></main></body></html>"
    )
    return "".join(out)
