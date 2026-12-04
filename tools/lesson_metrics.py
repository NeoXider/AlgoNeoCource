"""Course-wide prose, concept and difficulty metrics (Python standard library).

Concept detection is a conservative lexical heuristic, not a C# parser. Code
uses exclude comments and literals. Editor concepts may start in prose/steps;
programming ideas start in theory sections rather than template keywords.
An explanation marker does not prove that the explanation is pedagogically sound.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from statistics import mean


DIFFICULTY_WEIGHTS = {
    "csharp_load": 30,
    "unity_load": 5,
    "code_lines": 25,
    "max_code_block_lines": 10,
    "practice_steps": 10,
    "prose_words": 10,
    "avg_sentence_words": 10,
}

from lesson_concepts import CONCEPTS

WORD_RE = re.compile(r"[^\W_]+(?:[-’'][^\W_]+)*", re.UNICODE)
TOKEN_RE = re.compile(
    r'//[^\n]*|/\*[\s\S]*?(?:\*/|\Z)|'
    r'(?:\$@|@\$|@)"(?:""|[^"])*(?:"|\Z)|'
    r'\$?"(?:\\.|[^"\\])*(?:"|\Z)|'
    r"'(?:\\.|[^'\\])*(?:'|\Z)"
)


def code_for_matching(code: str) -> str:
    """Mask comments and literals, preserving offsets/newlines and $" syntax."""
    def mask(match: re.Match) -> str:
        token = match.group()
        blank = "".join("\n" if c == "\n" else " " for c in token)
        if token.startswith(('$"', '$@"', '@$"')):
            prefix = token[:token.index('"') + 1]
            return prefix + blank[len(prefix):]
        return blank
    return TOKEN_RE.sub(mask, code)


def marker_pattern(markers: list[str]) -> re.Pattern:
    """Literal markers, bounded in both Latin and Cyrillic; no stem substrings."""
    alternatives = []
    for marker in markers:
        before = r"(?<!\w)" if re.match(r"\w", marker[0]) else ""
        after = r"(?!\w)" if re.match(r"\w", marker[-1]) else ""
        alternatives.append(before + re.escape(marker) + after)
    return re.compile("|".join(alternatives) or r"(?!)", re.I | re.UNICODE)


def marker_text(text: str, concept: dict) -> str:
    if concept["id"] == "list":
        text = re.sub(r"\bScene List\b", "", text, flags=re.I)
    if concept["id"] in {"rigidbody_3d", "collider_3d"}:
        # Editor names contain a space: "Rigidbody 2D" is not 3D Rigidbody.
        text = re.sub(r"\b(?:Rigidbody|(?:Box|Circle|Capsule|Polygon)\s+)?Collider\s+2D\b|\bRigidbody\s+2D\b",
                      "", text, flags=re.I)
    if concept.get("keyword"):
        # A named control such as Switch Profile is not a language keyword.
        text = re.sub(r"\x60([^\x60]*)\x60", lambda m: m[1]
                      if m[1].casefold() in {v.casefold() for v in concept["markers"]}
                      else "", text)
    return text.replace("\x60", "").replace("**", "")


def lesson_parts(text: str) -> tuple[list[dict], list[dict]]:
    """Prose lines and C# blocks with original Markdown line/slide positions.

    All fenced languages (also tilde fences) are excluded from prose. This
    includes the whole quiz YAML, rather than counting its questions as prose.
    """
    prose, blocks = [], []
    fence = None
    body = []
    language = ""
    slide = 0
    start = 0
    segment = 0
    theory = False
    for line_no, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if fence:
            if re.fullmatch(re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*", stripped):
                if language == "csharp":
                    blocks.append({"text": "\n".join(body), "line": start, "slide": slide,
                                   "end_line": line_no, "segment": segment, "theory": theory})
                fence = None
                body = []
            else:
                body.append(line)
            continue
        opening = re.match(r"^(\x60{3,}|~{3,})(.*)$", stripped)
        if opening:
            segment += 1
            fence = opening[1]
            language = opening[2].strip()
            start = line_no + 1
        elif stripped == "---":
            slide += 1
            prose.append({"text": "", "line": line_no, "slide": slide})
        else:
            if re.match(r"^#{1,2}\s+", stripped):
                theory = bool(re.match(r"^##\s+Теория\b", stripped, re.I))
            prose.append({"text": line, "line": line_no, "slide": slide,
                          "segment": segment, "theory": theory})
    return prose, blocks


def prose_text(prose: list[dict]) -> str:
    text = "\n".join(p["text"] for p in prose)
    # Keep visible link labels/alt text, not link destinations or HTML syntax.
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    # Do not mistake inline C# generics or comparisons for HTML tags.
    text = re.sub(
        r"</?(?:br|p|div|span|a|img|details|summary|strong|em|code|pre|h[1-6])(?:\s[^>\n]*)?/?>",
        "", text, flags=re.I,
    )
    return text


def numeric_order(path: Path) -> tuple:
    module = re.fullmatch(r"m(\d+)", path.parent.name)
    lesson = re.fullmatch(r"y(\d+)", path.stem)
    return (int(module[1]) if module else 10**9,
            int(lesson[1]) if lesson else 10**9, path.as_posix())


def course_files(root: Path, extra: list[Path]) -> tuple[list[Path], str]:
    files = {p.resolve() for p in root.glob("m*/y*.md")
             if re.fullmatch(r"m\d+", p.parent.name) and re.fullmatch(r"y\d+", p.stem)}
    files.update(p.resolve() for p in extra)
    fallback = sorted(files, key=numeric_order)
    manifest = root.resolve().parent / "course2.json"
    if not manifest.exists():
        return fallback, "module/lesson number (course2.json absent)"
    data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    ordered = []
    for item in data.get("lessons", []):
        path = (manifest.parent / item.get("file", "")).resolve()
        # A copied lessons root can still use the manifest's lesson ids/order.
        if path not in files:
            match = re.search(r"(m\d+)(y\d+)$", item.get("id", ""))
            path = (root / match[1] / (match[2] + ".md")).resolve() if match else path
        if path in files and path not in ordered:
            ordered.append(path)
    return ordered + [p for p in fallback if p not in ordered], str(manifest)


def concept_info(concept: dict) -> dict:
    return {k: concept[k] for k in ("id", "label", "category", "weight")}


def measure(path: Path, code_block_reader=None) -> dict:
    source = path.read_text(encoding="utf-8-sig")
    prose, blocks = lesson_parts(source)
    text = prose_text(prose)
    words = len(WORD_RE.findall(text))
    sentences = re.split(r"[.!?…]+(?:\s+|$)|\n\s*\n|\n(?=\s*(?:[-*]\s|#{1,6}\s|\d+[.)]\s))", text)
    lengths = [len(WORD_RE.findall(s)) for s in sentences if WORD_RE.search(s)]
    bodies = (code_block_reader(source.splitlines()) if code_block_reader
              else [b["text"].splitlines() for b in blocks])
    sizes = [sum(bool(line.strip()) for line in body) for body in bodies]
    for block in blocks:
        block["clean"] = code_for_matching(block["text"])
        # String escapes are meaningful only inside ordinary string literals.
        block["literals"] = TOKEN_RE.sub(
            lambda m: m[0] if m[0].startswith(('"', '$"'))
            else "".join("\n" if c == "\n" else " " for c in m[0]), block["text"])
    uses, explanations, introductions = {}, {}, {}
    prose_matches = set()
    for concept in CONCEPTS:
        cid = concept["id"]
        is_idea = concept.get("introduction") == "theory"
        pattern = re.compile(concept.get("literal_regex") or concept["regex"] or r"(?!)")
        prose_pattern = marker_pattern(concept["markers"])
        first_block = None
        for block in blocks:
            clean = block["literals"] if concept.get("literal_regex") else block["clean"]
            match = pattern.search(clean)
            if match:
                uses[cid] = {"line": block["line"] + clean[:match.start()].count("\n"),
                             "slide": block["slide"], "basis": "code"}
                first_block = block
                break
        for line in prose:
            if not prose_pattern.search(marker_text(line["text"], concept)):
                continue
            prose_matches.add(cid)
            if not is_idea or line.get("theory"):
                explanations[cid] = {"line": line["line"], "slide": line["slide"],
                                     "basis": "theory" if is_idea else "prose_marker"}
                break
        # Anonymous explanation immediately following the first code block,
        # bounded by any next fence or slide break. Headings alone do not count.
        if first_block and not is_idea:
            following = next((p for p in prose
                              if p["line"] > first_block["end_line"]
                              and p["slide"] == first_block["slide"]
                              and p.get("segment") == first_block["segment"]
                              and not p["text"].lstrip().startswith("#")
                              and WORD_RE.search(p["text"])), None)
            if following and (cid not in explanations or following["line"] < explanations[cid]["line"]):
                explanations[cid] = {"line": following["line"], "slide": following["slide"],
                                     "basis": "following_prose"}
        candidates = ([explanations[cid]] if cid in explanations else [])
        if cid in uses and not is_idea:
            candidates.append(uses[cid])
        if candidates:
            introductions[cid] = min(candidates, key=lambda x: x["line"])
    return {
        "lesson": f"{path.parent.name}/{path.stem}", "module": path.parent.name,
        "prose_words": words, "reading_minutes": words / 130,
        "avg_sentence_words": mean(lengths) if lengths else 0,
        "long_sentences": sum(n > 25 for n in lengths),
        "code_lines": sum(sizes), "max_code_block_lines": max(sizes, default=0),
        "practice_steps": len(re.findall(r"(?m)^###\s+(Шаг|Часть|Задание)\b", source)),
        "_uses": uses, "_explanations": explanations, "_introductions": introductions,
        "_prose_matches": prose_matches,
    }


def declared_topics(path: Path) -> dict[str, list[str]]:
    """Read the U2 lesson table; escaped pipes remain inside the topics cell."""
    if not path.exists():
        return {}
    topics = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        match = re.fullmatch(r"[MМ](\d+)[УуYy](\d+)", cells[0]) if cells else None
        if not match or len(cells) < 4:
            continue
        cell = cells[3].replace(r"\|", "|")
        # Commas within inline code/generics/parentheses are not topic separators.
        parts, current, depth, inline = [], [], 0, False
        for char in cell:
            if char == "\x60":
                inline = not inline
            if not inline and char in "(<":
                depth += 1
            elif not inline and char in ")>":
                depth = max(0, depth - 1)
            if char == "," and not inline and not depth:
                parts.append("".join(current).strip())
                current = []
            else:
                current.append(char)
        parts.append("".join(current).strip())
        topics[f"m{match[1]}/y{match[2]}"] = [p for p in parts if p]
    return topics


TOPIC_ALIASES = {
    "arithmetic": ["+", "-", "*", "/", "%"],
    "void": ["методы"], "object_role_state": ["объект = роль + состояние + умения"],
    "object_references": ["ссылки между объектами"],
    "state_owner": ["владелец состояния"],
    "settings_state": ["состояние рядом с настройкой"],
    "particles": ["VFX", "эффект", "эффекты"], "audio": ["звук"],
    "builds": ["билд", "сборка"], "scene_manager": ["SceneManager.LoadScene"],
}


def topic_matches(topic: str, concept: dict) -> bool:
    text = marker_text(topic, concept)
    if marker_pattern(concept["markers"] + TOPIC_ALIASES.get(concept["id"], [])).search(text):
        return True
    if concept["id"] == "multilevel_inheritance" and re.search(r"\w+\s*→\s*\w+\s*→\s*\w+", text):
        return True
    return bool(concept["regex"] and re.search(concept["regex"], text))


def build_analysis(root: Path, selected: list[Path], reports: list[dict],
                   module_rows: list[dict], global_issues: list[str], code_block_reader=None) -> dict:
    paths, order_source = course_files(root, selected)
    all_metrics = [measure(path, code_block_reader) for path in paths]
    topics_path = root.resolve().parent / "U2.md"
    topics = declared_topics(topics_path)
    lesson_order = {row["lesson"]: i for i, row in enumerate(all_metrics)}
    course_lessons = [lesson for lesson in lesson_order if re.fullmatch(r"m\d+/y\d+", lesson)]
    course_lesson_set = set(course_lessons)
    first_uses, first_explained, first_introduced = {}, {}, {}
    # A mere prose mention of unused syntax does not make it a taught construct.
    # Editor concepts and theory ideas intentionally need no C# occurrence.
    active = {c["id"] for c in CONCEPTS if any(
        c["id"] in r["_uses"] or (
            (c.get("prose_use") or c.get("introduction") == "theory")
            and c["id"] in r["_introductions"]) for r in all_metrics)}
    for row in all_metrics:
        for cid, pos in row["_uses"].items():
            first_uses.setdefault(cid, {"lesson": row["lesson"], **pos})
        for cid, pos in row["_explanations"].items():
            if cid in active:
                first_explained.setdefault(cid, {"lesson": row["lesson"], **pos})
        for cid, pos in row["_introductions"].items():
            if cid in active:
                first_introduced.setdefault(cid, {"lesson": row["lesson"], **pos})
    reuse_lessons = {cid: [] for cid in first_introduced}
    for row in all_metrics:
        row["new_concepts"], row["new_unity_concepts"] = [], []
        row["detected_csharp_concepts"], row["detected_unity_concepts"] = [], []
        row["reinforced_concepts"], row["reinforced_unity_concepts"] = [], []
        row["unexplained_concepts"] = []
        lesson = row["lesson"]
        mentions = row["_uses"].keys() | row["_prose_matches"]
        for concept in CONCEPTS:
            cid = concept["id"]
            if cid not in active:
                continue
            info = concept_info(concept)
            category = concept["category"]
            introduced = first_introduced.get(cid)
            intro_lesson = introduced["lesson"] if introduced else None
            lesson_field = "concepts" if category == "csharp" else "unity_concepts"
            if intro_lesson == lesson:
                row[f"new_{lesson_field}"].append(info)
            reinforced = (intro_lesson is not None and lesson in course_lesson_set
                          and lesson_order[intro_lesson] < lesson_order[lesson] and cid in mentions)
            if reinforced:
                row[f"reinforced_{lesson_field}"].append(info)
                reuse_lessons[cid].append(lesson)
            detected = (cid in row["_introductions"] if concept.get("introduction") == "theory"
                        else cid in row["_uses"] or cid in row["_explanations"])
            if detected or reinforced:
                row[f"detected_{category}_concepts"].append(info)
            use = row["_uses"].get(cid)
            # Theory ideas deliberately ignore early template keywords.
            if not use or concept.get("introduction") == "theory":
                continue
            # Prose-only introduction in a preceding lesson is explained by definition.
            earlier_intro = introduced and introduced["basis"] != "code" and (
                lesson_order[introduced["lesson"]] < lesson_order[row["lesson"]])
            explanation = first_explained.get(cid)
            earlier_explanation = explanation and (
                lesson_order[explanation["lesson"]] < lesson_order[row["lesson"]])
            current = row["_explanations"].get(cid)
            if not earlier_intro and not earlier_explanation and (
                not current or current["slide"] > use["slide"] + 3
            ):
                row["unexplained_concepts"].append({
                    **info, "lesson": row["lesson"], "first_code_line": use["line"],
                    "first_code_slide": use["slide"] + 1,
                })
        row["new_concepts_count"] = len(row["new_concepts"])
        row["new_concept_load"] = sum(c["weight"] for c in row["new_concepts"])
        row["csharp_load"] = row["new_concept_load"]
        row["new_unity_concepts_count"] = len(row["new_unity_concepts"])
        row["unity_load"] = sum(c["weight"] for c in row["new_unity_concepts"])
        row["reinforced_concepts_count"] = len(row["reinforced_concepts"])
        row["reinforced_unity_concepts_count"] = len(row["reinforced_unity_concepts"])
        row["declared_topics_available"] = row["lesson"] in topics
        row["declared_topics"] = topics.get(row["lesson"], [])
        detected_ids = {c["id"] for c in row["detected_csharp_concepts"] + row["detected_unity_concepts"]}
        detected_catalogue = [c for c in CONCEPTS if c["id"] in detected_ids]
        row["declared_topics_without_detected_concept"] = [
            t for t in row["declared_topics"] if not any(topic_matches(t, c) for c in detected_catalogue)]
        row["detected_csharp_not_declared"] = (
            [concept_info(c) for c in detected_catalogue if c["category"] == "csharp"
             and not any(topic_matches(t, c) for t in row["declared_topics"])]
            if row["declared_topics_available"] else [])
    reference = [r for r in all_metrics if r["module"] == "m4"]
    maxima = {key: max((r[key] for r in reference), default=0) for key in DIFFICULTY_WEIGHTS}
    maxima["new_concepts"] = max((r["new_concepts_count"] for r in reference), default=0)
    maxima["new_concept_load"] = maxima["csharp_load"]
    for row in all_metrics:
        row["difficulty_components"] = {
            key: weight * min(row[key] / maxima[key], 1.5)
            if maxima[key] else (weight * 1.5 if row[key] else 0)
            for key, weight in DIFFICULTY_WEIGHTS.items()}
        row["difficulty_raw"] = sum(row["difficulty_components"].values())
        row["difficulty"] = min(100.0, row["difficulty_raw"]) if reference else None
    maxima["difficulty"] = max((r["difficulty"] for r in reference), default=None)
    selected_paths = {path.resolve(): report for path, report in zip(selected, reports)}
    lessons, violations = [], []
    for path, row in zip(paths, all_metrics):
        if path not in selected_paths:
            continue
        old = selected_paths[path]
        row.update(existing=old, file=old["file"], checks=old["check"], quizzes=old["quiz"])
        row["ceiling_flags"] = []
        if reference and row["module"] != "m4":
            for metric in ("difficulty", "code_lines", "new_concepts", "new_concept_load", "max_code_block_lines"):
                value = row["new_concepts_count"] if metric == "new_concepts" else row[metric]
                if value > maxima[metric]:
                    row["ceiling_flags"].append(metric)
                    violations.append({"lesson": row["lesson"], "metric": metric,
                                       "value": value, "m4_max": maxima[metric]})
        lessons.append({key: value for key, value in row.items() if not key.startswith("_")})
    modules = []
    for summary in module_rows:
        group = [r for r in lessons if r["module"] == summary["Module"]]
        scores = [r["difficulty"] for r in group if r["difficulty"] is not None]
        totals = {key: sum(r[key] for r in group) for key in (
            "prose_words", "reading_minutes", "long_sentences", "code_lines",
            "practice_steps", "checks", "quizzes", "csharp_load", "unity_load")}
        modules.append({
            **summary, **totals,
            "avg_sentence_words": mean(r["avg_sentence_words"] for r in group),
            "max_code_block_lines": max(r["max_code_block_lines"] for r in group),
            "avg_difficulty": mean(scores) if scores else None,
            "max_difficulty": max(scores, default=None),
            "total_new_concepts": sum(r["new_concepts_count"] for r in group),
            "total_new_concept_load": sum(r["new_concept_load"] for r in group),
            "total_new_unity_concepts": sum(r["new_unity_concepts_count"] for r in group),
            "unexplained_concepts_count": sum(len(r["unexplained_concepts"]) for r in group),
            "ceiling_violations": sum(len(r["ceiling_flags"]) for r in group)})
    timeline, not_used = [], []
    for concept in CONCEPTS:
        cid = concept["id"]
        reused = reuse_lessons.get(cid, [])
        entry = {
            **concept_info(concept), "first_use": first_uses.get(cid),
            "first_introduced": first_introduced.get(cid), "first_explained": first_explained.get(cid),
            "reuse_lessons": reused, "reuse_count": len(reused),
            "last_reuse_lesson": reused[-1] if reused else None}
        (timeline if entry["first_introduced"] or entry["first_use"] else not_used).append(entry)
    csharp_introduced = sorted(
        (c for c in timeline if c["category"] == "csharp" and c["first_introduced"]
         and c["first_introduced"]["lesson"] in course_lesson_set),
        key=lambda c: (lesson_order[c["first_introduced"]["lesson"]], c["first_introduced"]["line"]),
    )
    without_repetition = [
        {**concept_info(c), "lesson": c["first_introduced"]["lesson"]}
        for c in csharp_introduced
        if not c["reuse_count"] and c["first_introduced"]["lesson"] != course_lessons[-1]
        and c["first_introduced"]["lesson"].split("/")[0] in {"m2", "m3", "m4", "m5"}
    ]
    unexplained = [f for row in lessons for f in row["unexplained_concepts"]]
    return {
        "schema_version": 3, "root": str(root), "order_source": order_source,
        "scope": "selected lessons; concept timeline, repetition diagnostic and m4 baseline use the whole root",
        "course_lessons": course_lessons,
        "declared_topics_source": str(topics_path) if topics_path.exists() else None,
        "concept_catalogue": CONCEPTS,
        "difficulty": {
            "weights": DIFFICULTY_WEIGHTS, "component_cap": 1.5, "score_cap": 100,
            "formula": "min(100, sum(weight * min(value / m4_max, 1.5)))",
            "zero_reference": "zero value = 0; positive value = capped 1.5",
            "m4_maxima": maxima, "reference_lessons": [r["lesson"] for r in reference],
            "note": ("Normalisation uses module 4 of the whole root."
                     if reference else "Module 4 absent: difficulty unavailable; no ceiling comparisons.")},
        "summary": {
            "lessons": len(lessons), "modules": len(modules),
            "contains_mismatches": sum(r["contains_failed"] for r in reports),
            "rule_errors": sum(len(r["rule_notes"].split("; ")) if r["rule_notes"] else 0 for r in reports),
            "ceiling_violations": len(violations), "unexplained_concepts": len(unexplained)},
        "lessons": lessons, "modules": modules, "concept_timeline": timeline,
        "not_used_concepts": not_used, "ceiling_violations": violations,
        "concepts_without_repetition": without_repetition,
        "unexplained_concepts": unexplained, "global_issues": global_issues}


