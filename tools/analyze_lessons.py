#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Analyze AlgoNeo course Markdown lessons.

Examples:
  py tools/analyze_lessons.py --root lessons2
  py tools/analyze_lessons.py --root lessons2 --module m5
  py tools/analyze_lessons.py --root lessons2 --module m5 --details
  py tools/analyze_lessons.py --root lessons2 --module m5 --csv lesson-report.csv
  py tools/analyze_lessons.py --root lessons2 --allow-quiz-without-explanations
  py tools/analyze_lessons.py --root lessons2 --skip-contains
  py tools/analyze_lessons.py --root lessons2 --html report.html --json report.json

Besides the methodology norms the script also validates every ```check block:
each `contains` is bound to the nearest preceding `filename` (the same way the
Unity checker does) and must literally occur in the matching
source/<module>/<lesson>/<file> (the code a student has at the end of the lesson). It also measures code load: size of csharp
blocks, streaks of consecutive code slides and the size of practice sections.

Difficulty (0–100) adds weighted C# concept load (30%), Unity load (5%), code lines (25%),
largest code block (10%), practice steps (10%), prose words (10%) and average
sentence length (10%). Each value is divided by its maximum across module 4
of the whole root and capped at 1.5; the final sum is capped at 100. Concept
first use, explanation and later reuse follow course2.json order, then numeric lesson order.
The existing quality score and checks are independent of these new metrics.
C# programming ideas are introduced by theory sections rather than template
keywords. U2.md declared lesson topics are compared with detected concepts.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import mean

from lesson_metrics import build_analysis
from lesson_report_html import render_html


@dataclass
class Block:
    kind: str
    start_line: int
    end_line: int | None
    text: str


@dataclass
class LessonReport:
    file: str
    slides: int
    quiz: int
    check: int
    rules: int
    steps: int
    h2: int
    h3: int
    theory: int
    practice: int
    explain: int
    questions: int
    lifehack: int
    error_help: int
    verify_text: int
    quiz_no_explain: int
    long_slides: int
    empty_slides: int
    code_blocks: int
    code_lines: int
    long_code_blocks: int
    max_code_streak: int
    multi_code_slides: int
    contains_checked: int
    contains_failed: int
    score: int
    issues: str
    quiz_notes: str
    check_notes: str
    repeat_notes: str
    optional_rules: int
    rule_notes: str
    chunk_notes: str


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="lessons2", help="Lessons root folder.")
    parser.add_argument("--module", default="", help="Optional module folder, e.g. m5.")
    parser.add_argument("--min-slides", type=int, default=22)
    parser.add_argument("--min-quizzes", type=int, default=5)
    parser.add_argument("--min-checks", type=int, default=2)
    parser.add_argument("--min-steps", type=int, default=4)
    parser.add_argument("--min-explain", type=int, default=5)
    parser.add_argument("--min-lifehacks", type=int, default=1)
    parser.add_argument("--max-long-slides", type=int, default=2)
    parser.add_argument("--long-slide-chars", type=int, default=1400)
    parser.add_argument(
        "--max-code-block-lines",
        type=int,
        default=20,
        help="Maximum lines in a single csharp block before it is flagged.",
    )
    parser.add_argument(
        "--max-code-streak",
        type=int,
        default=4,
        help="Maximum number of consecutive code slides before it is flagged.",
    )
    parser.add_argument(
        "--max-practice-steps",
        type=int,
        default=6,
        help="Maximum steps in one practice section before it is flagged as oversized.",
    )
    parser.add_argument(
        "--max-practice-code-lines",
        type=int,
        default=55,
        help="Maximum csharp lines in one practice section before it is flagged as oversized.",
    )
    parser.add_argument(
        "--skip-contains",
        action="store_true",
        help="Do not verify check/contains rules against the source/ lesson snapshots.",
    )
    parser.add_argument(
        "--allow-quiz-without-explanations",
        action="store_true",
        help="Do not flag quizzes that are not followed by a nearby explanation slide.",
    )
    parser.add_argument(
        "--include-support-files",
        action="store_true",
        help="Include non-lesson Markdown files such as summaries and guides.",
    )
    parser.add_argument(
        "--details",
        action="store_true",
        help="Print exact quiz ids/lines that are not followed by a nearby explanation slide.",
    )
    parser.add_argument("--csv", default="", help="Optional CSV output path.")
    parser.add_argument("--html", default="", help="Write one offline HTML report with inline SVG charts.")
    parser.add_argument("--json", default="", help="Write all metrics, concept timeline and violations as JSON.")
    return parser.parse_args()


def rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path)


def count(pattern: str, text: str, flags: int = 0) -> int:
    return len(re.findall(pattern, text, flags))


def fenced_blocks(lines: list[str], kind: str) -> list[Block]:
    blocks: list[Block] = []
    start_re = re.compile(rf"^```\s*{re.escape(kind)}\s*$")
    i = 0
    while i < len(lines):
        if not start_re.match(lines[i].strip()):
            i += 1
            continue

        start = i
        end: int | None = None
        j = i + 1
        while j < len(lines):
            if lines[j].strip() == "```":
                end = j
                break
            j += 1

        block_text = "\n".join(lines[start + 1 : end]) if end is not None else ""
        blocks.append(
            Block(
                kind=kind,
                start_line=start + 1,
                end_line=(end + 1) if end is not None else None,
                text=block_text,
            )
        )
        i = (end + 1) if end is not None else (start + 1)
    return blocks


def slide_stats(slides: list[list[str]], long_slide_chars: int) -> tuple[int, int, int]:
    texts = ["\n".join(slide).strip() for slide in slides]
    long_slides = sum(1 for slide in texts if len(slide) > long_slide_chars)
    empty_slides = sum(1 for slide in texts if not slide)
    return len(texts), long_slides, empty_slides


def quiz_id(block: Block) -> str | None:
    match = re.search(r"(?m)^id:\s*(\S+)", block.text)
    return match.group(1) if match else None


EXPLAIN_HEADING_RE = re.compile(
    r"^#{1,6}\s+("
    r"Пояснение|"
    r"Ответы|"
    r"Как работает|"
    r"Как читать|"
    r"Почему|"
    r"Что значит"
    r")"
)


def quiz_without_explanation(lines: list[str], quiz_blocks: list[Block]) -> list[str]:
    missing: list[str] = []
    for quiz in quiz_blocks:
        if quiz.end_line is None:
            missing.append(f"{quiz_id(quiz) or 'unknown'} at line {quiz.start_line}: unclosed")
            continue

        found = False
        start_index = quiz.end_line
        end_index = min(start_index + 18, len(lines))
        for line in lines[start_index:end_index]:
            stripped = line.strip()
            if stripped == "---":
                continue
            if re.match(r"^#{1,6}\s+", stripped):
                found = bool(EXPLAIN_HEADING_RE.search(stripped))
                break

        if not found:
            missing.append(f"{quiz_id(quiz) or 'unknown'} at line {quiz.start_line}")
    return missing


def split_slides(lines: list[str]) -> list[list[str]]:
    """Split a lesson into slides by top-level `---`, ignoring fenced code."""
    slides: list[list[str]] = []
    current: list[str] = []
    in_fence = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            current.append(line)
            continue
        if not in_fence and stripped == "---":
            slides.append(current)
            current = []
        else:
            current.append(line)
    slides.append(current)
    return slides


def csharp_blocks(slide: list[str]) -> list[list[str]]:
    """Return the bodies of all ```csharp blocks inside one slide."""
    blocks: list[list[str]] = []
    body: list[str] | None = None
    lang = ""
    for line in slide:
        stripped = line.strip()
        if stripped.startswith("```"):
            if body is None:
                lang = stripped[3:].strip()
                body = []
            else:
                if lang == "csharp":
                    blocks.append(body)
                body = None
                lang = ""
            continue
        if body is not None:
            body.append(line)
    return blocks


def scalar_value(raw: str) -> str:
    """Read a YAML-ish scalar the way the Unity checker does: quotes are honoured."""
    value = raw.strip()
    if value.startswith('"'):
        out: list[str] = []
        index = 1
        while index < len(value):
            char = value[index]
            if char == "\\" and index + 1 < len(value):
                out.append(value[index + 1])
                index += 2
                continue
            if char == '"':
                break
            out.append(char)
            index += 1
        return "".join(out)
    return value.split("#")[0].strip()


def check_groups(block: Block) -> tuple[list[tuple[str, list[str]]], list[str]]:
    """Group `contains` rules under the nearest preceding `filename`."""
    groups: list[tuple[str, list[str]]] = []
    orphans: list[str] = []
    current: tuple[str, list[str]] | None = None
    for line in block.text.splitlines():
        stripped = line.strip()
        match = re.match(r"^-?\s*filename\s*:\s*(.+)$", stripped)
        if match:
            current = (scalar_value(match.group(1)), [])
            groups.append(current)
            continue
        match = re.match(r"^-?\s*contains\s*:\s*(.+)$", stripped)
        if match:
            term = scalar_value(match.group(1))
            if current is None:
                orphans.append(term)
            else:
                current[1].append(term)
    return groups, orphans


# Правила, которые понимает плагин (AlgoNeoYamlChecker), и их параметры.
SCALAR_RULES = {"object_exists", "filename", "contains", "scene_name"}
NESTED_RULES = {
    "component_exists": {"object", "prefab", "type"},
    "field": {"object", "prefab", "type", "name", "equals", "count", "tolerance"},
}
# Правила плагина без компонента: On Click кнопки, список сцен сборки, Player Settings.
OTHER_RULES = {
    "onclick": {"object", "target", "method"},
    "event": {"object", "prefab", "type", "name", "target", "method"},
    "build_scene": {"name", "first"},
    "player_setting": {"name", "equals", "tolerance"},
}
TRUE_WORDS = {"true", "yes", "да"}
FALSE_WORDS = {"false", "no", "нет"}


@dataclass
class RuleItem:
    key: str
    value: str
    attrs: dict[str, str]
    line: int
    optional: bool = False


def _split_flow(text: str) -> list[str]:
    """Split `{ a: "x", b: 1 }` by commas outside quotes."""
    inner = text.strip()
    if inner.startswith("{"):
        inner = inner[1:]
    if inner.endswith("}"):
        inner = inner[:-1]
    parts: list[str] = []
    current = []
    quote = ""
    for char in inner:
        if quote:
            current.append(char)
            if char == quote:
                quote = ""
            continue
        if char in "\"'":
            quote = char
            current.append(char)
        elif char == ",":
            parts.append("".join(current))
            current = []
        else:
            current.append(char)
    parts.append("".join(current))
    return [part.strip() for part in parts if part.strip()]


def parse_rule_items(block: Block) -> list[RuleItem]:
    """Rule items of a check block, the way the plugin reads them.

    A dashed line starts a rule; the following non-dashed `key: value` lines indented deeper
    than the dash are its parameters (object/type/... and `optional`).
    """
    items: list[RuleItem] = []
    current: RuleItem | None = None
    current_indent = -1
    for offset, line in enumerate(block.text.splitlines()):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped == "rules:":
            continue
        indent = len(line) - len(line.lstrip())
        match = re.match(r"^(-\s*)?([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$", stripped)
        if not match:
            items.append(RuleItem("?", stripped, {}, block.start_line + 1 + offset))
            current = None
            continue
        dashed = bool(match.group(1))
        key = match.group(2).lower().replace("-", "_")
        rest = match.group(3)
        if not dashed and current is not None and indent > current_indent:
            current.attrs[key] = scalar_value(rest)
            continue
        if not dashed:
            # Заголовки блока вроде "type: scene" — плагин их пропускает.
            current = None
            continue
        current = RuleItem(key, "", {}, block.start_line + 1 + offset)
        current_indent = indent
        items.append(current)
        if rest.strip().startswith("{"):
            for part in _split_flow(rest):
                sub = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$", part)
                if sub:
                    current.attrs[sub.group(1).lower().replace("-", "_")] = scalar_value(sub.group(2))
        else:
            current.value = scalar_value(rest)
    for item in items:
        flag = item.attrs.pop("optional", None)
        if flag is not None:
            item.optional = flag.strip().lower() in TRUE_WORDS
            if flag.strip().lower() not in TRUE_WORDS | FALSE_WORDS:
                item.attrs["optional?"] = flag
    return items


def rule_errors(items: list[RuleItem]) -> list[str]:
    """Rules the plugin would fail on its own: unknown keys, missing or unknown parameters."""
    errors: list[str] = []
    for item in items:
        where = f"line {item.line}"
        if item.key in SCALAR_RULES:
            if not item.value:
                errors.append(f"{where}: {item.key} without value")
            extra = sorted(set(item.attrs) - set())
            if extra:
                errors.append(f"{where}: {item.key} has unknown parameters {extra}")
        elif item.key in NESTED_RULES:
            allowed = NESTED_RULES[item.key]
            attrs = dict(item.attrs)
            if item.key == "component_exists" and item.value and "type" not in attrs:
                attrs["type"] = item.value
            unknown = sorted(set(attrs) - allowed)
            if unknown:
                errors.append(f"{where}: {item.key} has unknown parameters {unknown}")
            if not attrs.get("type"):
                errors.append(f"{where}: {item.key} without type")
            if "object" in attrs and "prefab" in attrs:
                errors.append(f"{where}: {item.key} has both object and prefab")
            if item.key == "field":
                if not attrs.get("object") and not attrs.get("prefab"):
                    errors.append(f"{where}: field needs object or prefab")
                if not attrs.get("name"):
                    errors.append(f"{where}: field without name")
                if ("equals" in attrs) == ("count" in attrs):
                    errors.append(f"{where}: field needs exactly one of equals / count")
        elif item.key in OTHER_RULES:
            attrs = dict(item.attrs)
            unknown = sorted(set(attrs) - OTHER_RULES[item.key])
            if unknown:
                errors.append(f"{where}: {item.key} has unknown parameters {unknown}")
            if item.key == "onclick":
                for required in ("object", "target", "method"):
                    if not attrs.get(required):
                        errors.append(f"{where}: onclick without {required}")
            elif item.key == "event":
                if bool(attrs.get("object")) == bool(attrs.get("prefab")):
                    errors.append(f"{where}: event needs exactly one of object / prefab")
                for required in ("type", "name", "target", "method"):
                    if not attrs.get(required):
                        errors.append(f"{where}: event without {required}")
            elif item.key == "build_scene":
                if not (item.value or attrs.get("name")):
                    errors.append(f"{where}: build_scene without scene name")
                if "first" in attrs and attrs["first"].strip().lower() not in TRUE_WORDS | FALSE_WORDS:
                    errors.append(f"{where}: build_scene first must be true or false")
            elif item.key == "player_setting":
                if not attrs.get("name"):
                    errors.append(f"{where}: player_setting without name")
                if "equals" not in attrs:
                    errors.append(f"{where}: player_setting without equals")
        else:
            errors.append(f"{where}: unknown rule '{item.key}'")
    return errors


def check_atoms(block: Block) -> set[tuple[str, ...]]:
    """Turn a check block into a set of independent facts it verifies."""
    atoms: set[tuple[str, ...]] = set()
    filename = ""
    for item in parse_rule_items(block):
        attrs = item.attrs
        if item.key == "filename":
            filename = item.value
            atoms.add(("filename", item.value))
        elif item.key == "contains":
            atoms.add(("contains", filename, item.value))
        elif item.key == "component_exists":
            target = attrs.get("object") or ("prefab:" + attrs["prefab"] if attrs.get("prefab") else "")
            atoms.add(("component", target, attrs.get("type") or item.value))
        elif item.key == "field":
            target = attrs.get("object") or ("prefab:" + attrs.get("prefab", ""))
            expected = attrs.get("equals", "count=" + attrs.get("count", ""))
            atoms.add(("field", target, attrs.get("type", ""), attrs.get("name", ""), expected))
        else:
            atoms.add((item.key, item.value) + tuple(sorted(attrs.items())))
    return atoms


def repeated_checks(path: Path, check_blocks: list[Block]) -> list[str]:
    """Checks that verify nothing new and are green before the student does the step.

    Two cases: every rule was already checked earlier in this lesson, or the block looks only
    at script text that the previous lesson's result scripts already contain.
    """
    previous_dir = lesson_source_dir(path).parent / f"y{lesson_number(path) - 1}"
    previous_sources: dict[str, str | None] = {}

    def in_previous(filename: str, term: str | None) -> bool:
        if filename not in previous_sources:
            source_path = previous_dir / filename
            previous_sources[filename] = (
                source_path.read_text(encoding="utf-8") if source_path.exists() else None
            )
        source = previous_sources[filename]
        return source is not None and (term is None or term in source)

    notes: list[str] = []
    seen: set[tuple[str, ...]] = set()
    for block in check_blocks:
        atoms = check_atoms(block)
        if atoms and atoms <= seen:
            notes.append(f"line {block.start_line} (repeats earlier checks)")
        elif atoms and all(
            (atom[0] == "filename" and in_previous(atom[1], None))
            or (atom[0] == "contains" and in_previous(atom[1], atom[2]))
            for atom in atoms
        ):
            notes.append(f"line {block.start_line} (true since previous lesson)")
        seen |= atoms
    return notes


def verify_checks(path: Path, check_blocks: list[Block]) -> tuple[int, int, list[str]]:
    """Check that every `contains` literally occurs in the matching result script."""
    scripts_dir = lesson_source_dir(path)
    checked = 0
    failed = 0
    notes: list[str] = []

    for block in check_blocks:
        groups, orphans = check_groups(block)
        for term in orphans:
            failed += 1
            notes.append(f"line {block.start_line}: contains without filename -> {term}")
        for filename, terms in groups:
            if not terms:
                continue
            source_path = scripts_dir / filename
            if not source_path.exists():
                failed += len(terms)
                notes.append(f"line {block.start_line}: no result script {rel(source_path)}")
                continue
            # С плагина 1.7.0 `contains` сравнивается с учётом регистра — проверяем так же.
            source = source_path.read_text(encoding="utf-8")
            for term in terms:
                checked += 1
                if term not in source:
                    failed += 1
                    notes.append(f"line {block.start_line} [{filename}]: not found -> {term}")
    return checked, failed, notes


def chunk_stats(slides: list[list[str]], args: argparse.Namespace) -> dict[str, object]:
    """Measure code load: block sizes, streaks of code slides and practice sizes."""
    blocks_total = 0
    lines_total = 0
    long_blocks = 0
    multi_slides = 0
    streak = 0
    max_streak = 0
    notes: list[str] = []

    for slide in slides:
        blocks = csharp_blocks(slide)
        blocks_total += len(blocks)
        if len(blocks) > 1:
            multi_slides += 1
        for body in blocks:
            size = len([line for line in body if line.strip()])
            lines_total += size
            if size > args.max_code_block_lines:
                long_blocks += 1
                head = next((line.strip() for line in slide if line.strip()), "")
                notes.append(f"code block {size} lines: {head[:60]}")
        if blocks:
            streak += 1
            max_streak = max(max_streak, streak)
        else:
            streak = 0

    practices: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    for slide in slides:
        heading = next(
            (line.strip() for line in slide if re.match(r"^##\s+", line.strip())),
            None,
        )
        if heading:
            if current:
                practices.append(current)
                current = None
            if re.match(r"^##\s+Практика", heading):
                current = {"name": heading.lstrip("# ").strip(), "slides": 0, "steps": 0,
                           "blocks": 0, "lines": 0}
        if current is None:
            continue
        current["slides"] = int(current["slides"]) + 1
        current["steps"] = int(current["steps"]) + sum(
            1 for line in slide if re.match(r"^###\s+Шаг\b", line.strip())
        )
        blocks = csharp_blocks(slide)
        current["blocks"] = int(current["blocks"]) + len(blocks)
        current["lines"] = int(current["lines"]) + sum(
            len([line for line in body if line.strip()]) for body in blocks
        )
    if current:
        practices.append(current)

    for practice in practices:
        if (
            int(practice["steps"]) > args.max_practice_steps
            or int(practice["lines"]) > args.max_practice_code_lines
        ):
            notes.append(
                "%s: шагов=%d блоков=%d строк=%d"
                % (practice["name"][:40], practice["steps"], practice["blocks"], practice["lines"])
            )
    if max_streak > args.max_code_streak:
        notes.append(f"подряд слайдов с кодом: {max_streak}")

    return {
        "blocks": blocks_total,
        "lines": lines_total,
        "long_blocks": long_blocks,
        "multi_slides": multi_slides,
        "max_streak": max_streak,
        "notes": notes,
    }


def lesson_files(root: Path, module: str, include_support_files: bool) -> list[Path]:
    search_root = root / module if module else root
    if not search_root.exists():
        raise FileNotFoundError(f"Path not found: {search_root}")

    files = sorted(search_root.rglob("*.md"))
    if include_support_files:
        return files

    return [
        path
        for path in files
        if re.fullmatch(r"m\d+", path.parent.name) and re.fullmatch(r"y\d+", path.stem)
    ]


def score_issues(issues: list[str]) -> int:
    score = 100
    for issue in issues:
        if issue.startswith("slides"):
            score -= 15
        elif issue.startswith("quiz"):
            score -= 15
        elif issue.startswith("check"):
            score -= 10
        elif issue.startswith("steps"):
            score -= 10
        elif issue.startswith("explain"):
            score -= 10
        elif issue.startswith("lifehack"):
            score -= 5
        elif issue.startswith("missing"):
            score -= 10
        elif issue.startswith("unbalanced"):
            score -= 25
        elif issue.startswith("contains"):
            score -= 25
        elif issue.startswith("long code"):
            score -= 8
        elif issue.startswith("too many") or issue.startswith("empty"):
            score -= 8
        else:
            score -= 5
    return max(score, 0)


def lesson_source_dir(path: Path) -> Path:
    """Code snapshot at the end of a lesson: lessons2/m5/y3.md -> source/m5/y3."""
    return path.resolve().parents[2] / "source" / path.parent.name / path.stem


def lesson_number(path: Path) -> int:
    match = re.fullmatch(r"y(\d+)", path.stem)
    return int(match.group(1)) if match else 0


def analyze_file(
    path: Path,
    args: argparse.Namespace,
    quiz_ids: dict[str, str],
    global_issues: list[str],
    last_lesson_by_module: dict[str, int],
) -> LessonReport:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    relative = rel(path)

    slide_list = split_slides(lines)
    slides, long_slides, empty_slides = slide_stats(slide_list, args.long_slide_chars)
    chunks = chunk_stats(slide_list, args)
    quizzes = fenced_blocks(lines, "quiz")
    checks = fenced_blocks(lines, "check")
    if args.skip_contains:
        contains_checked, contains_failed, check_notes = 0, 0, []
    else:
        contains_checked, contains_failed, check_notes = verify_checks(path, checks)
    repeat_notes = repeated_checks(path, checks)
    rule_items = [item for block in checks for item in parse_rule_items(block)]
    rule_notes = [note for block in checks for note in rule_errors(parse_rule_items(block))]
    module = path.parent.name
    current_lesson = lesson_number(path)
    is_edge_lesson = current_lesson == 1 or current_lesson == last_lesson_by_module.get(module)
    min_slides = min(args.min_slides, 18) if is_edge_lesson else args.min_slides
    min_steps = min(args.min_steps, 2) if is_edge_lesson else args.min_steps

    for quiz in quizzes:
        qid = quiz_id(quiz)
        if not qid:
            global_issues.append(f"Quiz without id in {relative} line {quiz.start_line}")
            continue
        if qid in quiz_ids:
            global_issues.append(f"Duplicate quiz id '{qid}' in {relative} and {quiz_ids[qid]}")
        else:
            quiz_ids[qid] = relative

    quiz_no_explain = quiz_without_explanation(lines, quizzes)

    h2 = count(r"(?m)^##\s+", text)
    h3 = count(r"(?m)^###\s+", text)
    steps = count(r"(?m)^###\s+(Шаг|Часть|Задание)\b", text)
    theory = count(r"(?m)^##\s+Теория\b", text)
    practice = count(r"(?m)^##\s+Практика\b", text)
    explain = count(
        r"^##\s+Пояснение|^###\s+Пояснение|>\s+\*\*Как работает|>\s+\*\*По шагам",
        text,
        re.MULTILINE,
    )
    questions = count(r"(?m)^##\s+(Как|Почему|Что|Зачем|Когда)\b", text)
    lifehack = count(r"Лайфхак", text)
    breaks = count(r"(?m)^##\s+Перерыв\s*$", text)
    summary = count(r"(?m)^##\s+Итоги\s*$", text)
    error_help = count(
        r"NullReferenceException|ошибк|не работает|не появляется|не вызывается|"
        r"не двигается|не получает|не добавил|ничего не делает|проверь",
        text,
        re.IGNORECASE,
    )
    verify_text = count(r"Что проверить|Проверьте|чеклист|Play Mode|Console", text, re.IGNORECASE)
    rules = count(r"(?m)^rules:\s*$", text)
    fence_count = text.count("```")

    issues: list[str] = []
    if slides < min_slides:
        issues.append(f"slides<{min_slides}")
    if len(quizzes) < args.min_quizzes:
        issues.append(f"quiz<{args.min_quizzes}")
    if len(checks) < args.min_checks:
        issues.append(f"check<{args.min_checks}")
    if steps < min_steps:
        issues.append(f"steps<{min_steps}")
    if explain < args.min_explain:
        issues.append(f"explain<{args.min_explain}")
    if lifehack < args.min_lifehacks:
        issues.append(f"lifehack<{args.min_lifehacks}")
    if breaks == 0:
        issues.append("missing break")
    if summary == 0:
        issues.append("missing summary")
    if fence_count % 2:
        issues.append("unbalanced fences")
    if long_slides > args.max_long_slides:
        issues.append("too many long slides")
    if empty_slides:
        issues.append("empty slides")
    if quiz_no_explain and not args.allow_quiz_without_explanations:
        issues.append(f"quiz may lack explanation: {len(quiz_no_explain)}")
    rule_errors_count = sum(len(rule_errors(parse_rule_items(block))) for block in checks)
    if rule_errors_count:
        issues.append(f"check rule errors: {rule_errors_count}")
    if contains_failed:
        issues.append(f"contains not found: {contains_failed}")
    if int(chunks["long_blocks"]):
        issues.append(f"long code blocks: {chunks['long_blocks']}")

    return LessonReport(
        file=relative,
        slides=slides,
        quiz=len(quizzes),
        check=len(checks),
        rules=rules,
        steps=steps,
        h2=h2,
        h3=h3,
        theory=theory,
        practice=practice,
        explain=explain,
        questions=questions,
        lifehack=lifehack,
        error_help=error_help,
        verify_text=verify_text,
        quiz_no_explain=len(quiz_no_explain),
        long_slides=long_slides,
        empty_slides=empty_slides,
        code_blocks=int(chunks["blocks"]),
        code_lines=int(chunks["lines"]),
        long_code_blocks=int(chunks["long_blocks"]),
        max_code_streak=int(chunks["max_streak"]),
        multi_code_slides=int(chunks["multi_slides"]),
        contains_checked=contains_checked,
        contains_failed=contains_failed,
        score=score_issues(issues),
        issues="; ".join(issues),
        quiz_notes="; ".join(quiz_no_explain),
        check_notes="; ".join(check_notes),
        repeat_notes=", ".join(repeat_notes),
        optional_rules=sum(1 for item in rule_items if item.optional),
        rule_notes="; ".join(rule_notes),
        chunk_notes="; ".join(str(note) for note in chunks["notes"]),
    )


def module_name(file_path: str) -> str:
    normalized = file_path.replace("\\", "/")
    match = re.search(r"/(m\d+)/", "/" + normalized)
    return match.group(1) if match else "unknown"


def fmt(value: object) -> str:
    if isinstance(value, float):
        return f"{value:.1f}"
    return str(value)


def print_table(rows: list[dict[str, object]], columns: list[str]) -> None:
    if not rows:
        print("(no rows)")
        return

    widths = {column: len(column) for column in columns}
    for row in rows:
        for column in columns:
            widths[column] = max(widths[column], len(fmt(row.get(column, ""))))

    print(" ".join(column.ljust(widths[column]) for column in columns))
    print(" ".join("-" * widths[column] for column in columns))
    for row in rows:
        print(" ".join(fmt(row.get(column, "")).ljust(widths[column]) for column in columns))


def summarize(reports: list[LessonReport]) -> list[dict[str, object]]:
    groups: dict[str, list[LessonReport]] = {}
    for report in reports:
        groups.setdefault(module_name(report.file), []).append(report)

    rows: list[dict[str, object]] = []
    for module, group in sorted(groups.items()):
        rows.append(
            {
                "Module": module,
                "Lessons": len(group),
                "AvgSlides": mean(item.slides for item in group),
                "AvgQuiz": mean(item.quiz for item in group),
                "AvgCheck": mean(item.check for item in group),
                "AvgSteps": mean(item.steps for item in group),
                "AvgExplain": mean(item.explain for item in group),
                "AvgQuizNoExplain": mean(item.quiz_no_explain for item in group),
                "AvgCodeLines": mean(item.code_lines for item in group),
                "AvgScore": mean(item.score for item in group),
                "WeakLessons": sum(1 for item in group if item.issues),
            }
        )
    return rows


def main() -> int:
    # Works for the Windows console and redirected pipes; tolerate test streams
    # and hosts that expose no reconfigure() method.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
        except (AttributeError, OSError, ValueError):
            pass
    args = parse_args()
    root = Path(args.root)
    files = lesson_files(root, args.module, args.include_support_files)
    if not files:
        raise SystemExit(f"No lesson markdown files found under {root}")

    quiz_ids: dict[str, str] = {}
    global_issues: list[str] = []
    last_lesson_by_module: dict[str, int] = {}
    for path in files:
        if re.fullmatch(r"m\d+", path.parent.name):
            last_lesson_by_module[path.parent.name] = max(
                last_lesson_by_module.get(path.parent.name, 0),
                lesson_number(path),
            )

    reports = [
        analyze_file(path, args, quiz_ids, global_issues, last_lesson_by_module)
        for path in files
    ]

    print()
    print("Lesson quality analysis")
    search_root = root / args.module if args.module else root
    print(f"Root: {search_root}")
    print(
        "Thresholds: "
        f"slides>={args.min_slides}, quiz>={args.min_quizzes}, "
        f"check>={args.min_checks}, steps>={args.min_steps}, "
        f"explain>={args.min_explain}, lifehack>={args.min_lifehacks}"
    )
    print("Edge lesson rule: first and last lesson use relaxed slides>=18 and steps>=2.")
    print()

    report_rows = [asdict(report) for report in reports]
    print_table(
        report_rows,
        [
            "file",
            "slides",
            "quiz",
            "check",
            "steps",
            "lifehack",
            "explain",
            "error_help",
            "quiz_no_explain",
            "long_slides",
            "code_blocks",
            "code_lines",
            "max_code_streak",
            "score",
            "issues",
        ],
    )

    print()
    print("Module summary")
    print_table(
        summarize(reports),
        [
            "Module",
            "Lessons",
            "AvgSlides",
            "AvgQuiz",
            "AvgCheck",
            "AvgSteps",
            "AvgExplain",
            "AvgQuizNoExplain",
            "AvgCodeLines",
            "AvgScore",
            "WeakLessons",
        ],
    )

    total_contains = sum(report.contains_checked for report in reports)
    failed_contains = sum(report.contains_failed for report in reports)
    if not args.skip_contains:
        print()
        print(f"Check rules: contains verified {total_contains}, mismatches {failed_contains}")
        for report in reports:
            if report.check_notes:
                print(f"- {report.file}: {report.check_notes}")

    print()
    total_rules = sum(len(report.rule_notes.split("; ")) if report.rule_notes else 0 for report in reports)
    print(f"Check rule syntax: optional rules {sum(report.optional_rules for report in reports)}, "
          f"errors {total_rules}")
    for report in reports:
        if report.rule_notes:
            print(f"- {report.file}: {report.rule_notes}")

    repeated = [report for report in reports if report.repeat_notes]
    print()
    print("Always-green checks (soft, not scored): nothing in the block depends on the current step")
    if repeated:
        for report in repeated:
            print(f"- {report.file}: {report.repeat_notes}")
    else:
        print("(none)")

    chunky = [report for report in reports if report.chunk_notes]
    print()
    print("Code load warnings (soft, not scored)")
    if chunky:
        for report in chunky:
            print(f"- {report.file}: {report.chunk_notes}")
    else:
        print("(none)")

    if global_issues:
        print()
        print("Global issues")
        for issue in global_issues:
            print(f"- {issue}")

    weak = [report for report in reports if report.issues]
    if weak:
        print()
        print("Weak lessons")
        for report in weak:
            print(f"- {report.file}: {report.issues}")

    if args.details:
        detailed = [report for report in reports if report.quiz_notes]
        if detailed:
            print()
            print("Quiz explanation gaps")
            for report in detailed:
                print(f"- {report.file}: {report.quiz_notes}")

    if args.csv:
        with Path(args.csv).open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(asdict(reports[0]).keys()))
            writer.writeheader()
            writer.writerows(asdict(report) for report in reports)
        print()
        print(f"CSV written: {args.csv}")

    analysis = build_analysis(root, files, report_rows, summarize(reports), global_issues,
                              code_block_reader=csharp_blocks)
    print()
    print("Difficulty")
    print(analysis["difficulty"]["note"])
    if args.module:
        print("Concept first uses/explanations also follow the whole-root course order.")
    print_table(
        [
            {"lesson": row["lesson"], "difficulty": (round(row["difficulty"])
             if row["difficulty"] is not None else "n/a"),
             "new_concepts": row["new_concepts_count"],
             "csharp_load": row["new_concept_load"],
             "unity_count": row["new_unity_concepts_count"],
             "unity_load": row["unity_load"],
             "unexplained": len(row["unexplained_concepts"]),
             "ceiling_flags": ", ".join(row["ceiling_flags"])}
            for row in analysis["lessons"]
        ],
        ["lesson", "new_concepts", "csharp_load", "unity_count", "unity_load",
         "difficulty", "unexplained", "ceiling_flags"],
    )
    print()
    print("Unexplained concepts")
    if analysis["unexplained_concepts"]:
        for finding in analysis["unexplained_concepts"]:
            print(f"- {finding['lesson']}: {finding['label']} "
                  f"(line {finding['first_code_line']})")
    else:
        print("(none)")
    print()
    print("Repetition")
    print_table(
        [
            {"lesson": row["lesson"], "new_csharp": row["new_concepts_count"],
             "csharp_load": row["new_concept_load"], "reinforced": row["reinforced_concepts_count"]}
            for row in analysis["lessons"]
        ],
        ["lesson", "new_csharp", "csharp_load", "reinforced"],
    )
    print()
    print("Понятия без повторения")
    if analysis["concepts_without_repetition"]:
        for concept in analysis["concepts_without_repetition"]:
            print(f"- {concept['lesson']}: {concept['label']}")
    else:
        print("(none)")
    for output, content in (
        (args.html, render_html(analysis) if args.html else ""),
        (args.json, json.dumps(analysis, ensure_ascii=False, indent=2, allow_nan=False)
         if args.json else ""),
    ):
        if output:
            destination = Path(output)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(content + "\n", encoding="utf-8")
            print(f"Report written: {output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
