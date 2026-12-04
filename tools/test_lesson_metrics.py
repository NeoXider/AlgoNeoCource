"""Focused regression checks: python -m unittest discover -s tools -p test_lesson_metrics.py"""
from __future__ import annotations

import json
import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from lesson_metrics import (
    CONCEPTS, DIFFICULTY_WEIGHTS, build_analysis, code_for_matching,
    course_files, measure, declared_topics, marker_pattern,
)
from lesson_report_html import render_html, repetition_matrix


WORKSPACE = Path(__file__).resolve().parent


class ReportParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.svg_count = 0
        self.stack = []

    def handle_starttag(self, tag, attrs):
        self.svg_count += tag == "svg"
        for key, value in attrs:
            if key in {"href", "src", "action", "poster"}:
                assert not re.match(r"https?://|//", value or ""), (key, value)
        if tag not in {"meta", "br", "hr", "input", "img", "link"}:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in {"meta", "br", "hr", "input", "img", "link"}:
            self.stack.pop()

    def handle_endtag(self, tag):
        assert self.stack and self.stack.pop() == tag, tag


class MetricsTests(unittest.TestCase):
    def setUp(self):
        # All scratch writes remain inside the authorized workspace.
        self.tmp = tempfile.TemporaryDirectory(dir=WORKSPACE)
        self.base = Path(self.tmp.name)
        self.root = self.base / "lessons2"

    def tearDown(self):
        self.tmp.cleanup()

    def lesson(self, name, text):
        path = self.root / (name + ".md")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def report(self, path):
        row = measure(path)
        return {
            "file": str(path), "code_lines": row["code_lines"], "steps": row["practice_steps"],
            "check": 0, "quiz": 0, "contains_failed": 0, "rule_notes": "",
            "issues": "", "quiz_notes": "", "check_notes": "", "repeat_notes": "",
            "chunk_notes": "", "score": 100,
        }

    def analysis(self, selected):
        return build_analysis(self.root, selected, [self.report(p) for p in selected], [], [])

    def test_mask_comments_and_strings_preserves_offsets(self):
        code = ('// int x; $"false" Random.value\n'
                'string url = "https://example.test/Destroy()";\n'
                '/* List<int> a;\nlinearVelocity */\n'
                'string text = $"hello {x}";\n'
                'float x = Random.value;')
        clean = code_for_matching(code)
        self.assertEqual(len(clean), len(code))
        self.assertEqual(clean.count("\n"), code.count("\n"))
        self.assertNotIn("Destroy", clean)
        self.assertNotIn("List", clean)
        self.assertEqual(len(re.findall(r"Random\.value", clean)), 1)
        self.assertEqual(clean.count('$"'), 1)

    def test_prose_excludes_all_fences_and_quiz_yaml(self):
        path = self.lesson("m4/y1",
                           "Один два три.\n\n"
                           + " ".join(["слово"] * 26) + ".\n"
                           "~~~text\nскрытые слова\n~~~\n"
                           "\x60\x60\x60quiz\ntext: скрытый квиз\n\x60\x60\x60\n"
                           "\x60\x60\x60check\ncontains: скрытая проверка\n\x60\x60\x60\n"
                           "\x60\x60\x60csharp\nint n;\n\n// comment\n\x60\x60\x60\n")
        row = measure(path)
        self.assertEqual(row["prose_words"], 29)
        self.assertEqual(row["reading_minutes"], 29 / 130)
        self.assertEqual(row["long_sentences"], 1)
        self.assertEqual(row["avg_sentence_words"], 14.5)
        self.assertEqual(row["code_lines"], 2)
        self.assertEqual(row["max_code_block_lines"], 2)
        self.assertIn("int", row["_uses"])
        self.assertNotIn("int", row["_explanations"])

    def test_manifest_order_first_use_and_whole_root_filter(self):
        a = self.lesson("m2/y1", '\x60\x60\x60csharp\nint n;\n\x60\x60\x60\n')
        b = self.lesson("m4/y1", 'int объяснён.\n\x60\x60\x60csharp\nint n;\n\x60\x60\x60\n')
        c = self.lesson("m5/y1", '\x60\x60\x60csharp\nint n;\n\x60\x60\x60\n')
        manifest = {"lessons": [{"id": "l2m4y1", "file": "lessons2/m4/y1.md"},
                                 {"id": "l2m2y1", "file": "lessons2/m2/y1.md"}]}
        (self.base / "course2.json").write_text(json.dumps(manifest), encoding="utf-8")
        full = self.analysis([a, b, c])
        filtered = self.analysis([c])
        self.assertEqual([r["lesson"] for r in full["lessons"]], ["m4/y1", "m2/y1", "m5/y1"])
        self.assertEqual(full["concept_timeline"], filtered["concept_timeline"])
        self.assertEqual(full["lessons"][-1], filtered["lessons"][0])
        self.assertEqual(full["difficulty"], filtered["difficulty"])
        self.assertEqual(filtered["lessons"][0]["unexplained_concepts"], [])
        self.assertEqual(full["lessons"][0]["new_concepts_count"], 1)

    def test_inline_generics_comparisons_and_identifier_boundaries(self):
        path = self.lesson("m4/y1", "\x60List<TMP_Text>\x60: \x60index < 0 || index >= count\x60.\n"
                           "floating and print are not type names.\n"
                           "\x60\x60\x60csharp\nfloat n;\nint p;\nList<TMP_Text> names;\n\x60\x60\x60\n")
        row = measure(path)
        self.assertEqual(row["prose_words"], 14)
        self.assertNotIn("comparison", row["_uses"])
        self.assertNotIn("float", row["_explanations"])
        self.assertNotIn("int", row["_explanations"])

    def test_three_slide_grace_and_late_explanation(self):
        code = '\x60\x60\x60csharp\nvar s = $"x";\n\x60\x60\x60\n'
        a = self.lesson("m4/y1", code + "---\na\n---\nb\n---\nИнтерполяция.\n")
        self.assertEqual(self.analysis([a])["unexplained_concepts"], [])
        a.write_text(code + "---\na\n---\nb\n---\nc\n---\nИнтерполяция.\n", encoding="utf-8")
        result = self.analysis([a])
        self.assertEqual(result["unexplained_concepts"][0]["id"], "interpolation")
        self.assertEqual(result["unexplained_concepts"][0]["first_code_line"], 2)
        timeline = next(c for c in result["concept_timeline"] if c["id"] == "interpolation")
        self.assertEqual(timeline["first_explained"]["slide"], 4)

    def test_numeric_fallback_missing_reference_and_html(self):
        a = self.lesson("m5/y10", "Текст.\n")
        b = self.lesson("m5/y2", "Текст.\n")
        self.assertEqual(course_files(self.root, [a, b])[0], [b.resolve(), a.resolve()])
        result = self.analysis([a, b])
        self.assertIsNone(result["lessons"][0]["difficulty"])
        self.assertEqual(result["ceiling_violations"], [])
        # render_html expects a module list; empty modules also work for no bars.
        result["modules"] = [{"Module": "m5", **{k: 0 for k in (
            "Lessons", "AvgSlides", "AvgQuiz", "AvgCheck", "AvgSteps", "AvgExplain",
            "AvgQuizNoExplain", "AvgCodeLines", "AvgScore", "WeakLessons",
            "avg_difficulty", "max_difficulty", "total_new_concepts", "total_new_concept_load",
            "total_new_unity_concepts", "unity_load")}}]
        parser = ReportParser()
        parser.feed(render_html(result))
        parser.close()
        self.assertEqual(parser.stack, [])
        self.assertEqual(parser.svg_count, 7)

    def test_weight_formula_and_ceiling(self):
        a = self.lesson("m4/y1", "int.\n\x60\x60\x60csharp\nint n;\n\x60\x60\x60\n")
        b = self.lesson("m5/y1", "int float.\n\x60\x60\x60csharp\nint n;\nfloat f;\n\x60\x60\x60\n")
        result = self.analysis([a, b])
        row = result["lessons"][1]
        self.assertEqual(sum(DIFFICULTY_WEIGHTS.values()), 100)
        self.assertEqual(row["difficulty_components"]["csharp_load"], 30)
        self.assertEqual(row["difficulty_components"]["code_lines"], 25 * 1.5)
        self.assertEqual(row["difficulty"], min(100, sum(row["difficulty_components"].values())))
        self.assertIn("code_lines", row["ceiling_flags"])
        self.assertGreaterEqual(len(CONCEPTS), 45)
        self.assertEqual(len({c["id"] for c in CONCEPTS}), len(CONCEPTS))
        self.assertEqual(DIFFICULTY_WEIGHTS, {
            "csharp_load": 30, "unity_load": 5, "code_lines": 25, "max_code_block_lines": 10,
            "practice_steps": 10, "prose_words": 10, "avg_sentence_words": 10})
        self.assertTrue(all(c["weight"] in {1, 2, 3} for c in CONCEPTS))
        self.assertTrue(all(c["category"] in {"csharp", "unity"} for c in CONCEPTS))

    def test_following_prose_explains_without_repeating_api_name(self):
        a = self.lesson("m4/y1", "\x60\x60\x60csharp\nFindAnyObjectByType<Game>();\n\x60\x60\x60\n"
                        "Она ищет на сцене нужный объект.\n")
        result = self.analysis([a])
        self.assertEqual(result["unexplained_concepts"], [])
        entry = next(c for c in result["concept_timeline"] if c["id"] == "find_object")
        self.assertEqual(entry["first_explained"]["basis"], "following_prose")
        a.write_text("\x60\x60\x60csharp\nFindAnyObjectByType<Game>();\n\x60\x60\x60\n"
                     "\x60\x60\x60text\nother block\n\x60\x60\x60\nОна ищет объект.\n", encoding="utf-8")
        self.assertIn("find_object", [c["id"] for c in self.analysis([a])["unexplained_concepts"]])

    def test_word_boundaries_ui_names_and_unused_timeline(self):
        a = self.lesson("m4/y1", "Стратегия игры. Нажмите \x60Switch Profile\x60. Свойства объекта.\n")
        row = measure(a)
        self.assertNotIn("tags", row["_explanations"])
        self.assertNotIn("switch", row["_explanations"])
        self.assertNotIn("properties", row["_explanations"])
        result = self.analysis([a])
        unused = {c["id"] for c in result["not_used_concepts"]}
        self.assertTrue({"switch", "coroutines", "lambda", "properties", "static"} <= unused)
        self.assertFalse(marker_pattern(["тег"]).search("стратегия"))
        self.assertTrue(marker_pattern(["тег"]).search("Тег объекта"))

    def test_theory_introduces_ideas_after_template_code(self):
        a = self.lesson("m2/y1", "\x60\x60\x60csharp\npublic class Enemy { }\n\x60\x60\x60\n")
        b = self.lesson("m5/y2", "## Теория 1: Класс — чертёж, объект — экземпляр\n"
                        "### Настройка и состояние\nЭто называют инкапсуляцией.\n")
        c = self.lesson("m6/y4", "## Теория 2: Рост сложности — настройка и состояние\n")
        result = self.analysis([a, b, c])
        self.assertNotIn("class_objects", [c["id"] for c in result["lessons"][0]["new_concepts"]])
        ids = {c["id"] for c in result["lessons"][1]["new_concepts"]}
        self.assertTrue({"class_objects", "settings_state", "encapsulation"} <= ids)
        self.assertEqual(result["lessons"][2]["new_concepts_count"], 0)
        self.assertIn("settings_state", [c["id"] for c in result["lessons"][2]["detected_csharp_concepts"]])
        entry = next(c for c in result["concept_timeline"] if c["id"] == "class_objects")
        self.assertEqual(entry["first_use"]["lesson"], "m2/y1")
        self.assertEqual(entry["first_introduced"]["lesson"], "m5/y2")

    def test_catalogue_merges_and_distinct_parent_and_object_ideas(self):
        a = self.lesson("m5/y2", "## Теория 1: Класс — чертёж, объект — экземпляр\n"
                        "### Настройка и состояние\n"
                        "Пустая ссылка null. Ошибка NullReferenceException.\n")
        b = self.lesson("m5/y5", "## Теория 1: Наследование\n"
                        "Полиморфизм. Ссылки между объектами. Владелец состояния. virtual / override.\n"
                        "\x60\x60\x60csharp\nclass ArmoredEnemy : EnemyUnit\nbase.TakeDamage(damage);\n\x60\x60\x60\n")
        c = self.lesson("m6/y2", "## Теория 1: Многоуровневое наследование\n"
                        "### Расширение метода родителя через base\n"
                        "### Один компонент на разных объектах\n"
                        "Избегаем NullReferenceException.\n")
        d = self.lesson("m6/y3", "## Теория 1: Наследник заменяет умение родителя\n"
                        "Здесь override полностью заменяет поведение.\n"
                        "\x60\x60\x60csharp\npublic override void Shoot() {}\n\x60\x60\x60\n")
        result = self.analysis([a, b, c, d])
        catalogue = {c["id"]: c for c in result["concept_catalogue"]}
        self.assertTrue({"extend_parent", "component_reuse", "null_exception"}.isdisjoint(catalogue))
        first, second, third, fourth = result["lessons"]
        self.assertEqual({c["id"] for c in first["new_concepts"]},
                         {"class_objects", "settings_state", "null_checks"})
        self.assertEqual(first["new_concept_load"], 7)
        self.assertEqual(catalogue["settings_state"]["weight"], 1)
        self.assertEqual({c["id"] for c in second["new_concepts"]},
                         {"base", "virtual_override", "inheritance", "polymorphism",
                          "object_references", "state_owner"})
        self.assertEqual([c["id"] for c in third["new_concepts"]], ["multilevel_inheritance"])
        self.assertTrue({"base", "class_objects", "null_checks"}
                        <= {c["id"] for c in third["reinforced_concepts"]})
        self.assertIn("replace_parent", [c["id"] for c in fourth["new_concepts"]])
        self.assertEqual([c["id"] for c in fourth["reinforced_concepts"]], ["virtual_override"])

    def test_repetition_is_ordered_deduplicated_and_split_by_category(self):
        a = self.lesson("m3/y1", "Один метод с одной задачей.\n"
                        "\x60\x60\x60csharp\nclass Enemy {}\n\x60\x60\x60\n")
        b = self.lesson("m2/y1", "## Теория 1: Класс — чертёж, объект — экземпляр\n"
                        "Префаб и Rigidbody 2D.\n"
                        "\x60\x60\x60csharp\nint x;\n\x60\x60\x60\n")
        c = self.lesson("m4/y1", "Класс один, объектов два. Сделайте префаб.\n"
                        "\x60\x60\x60csharp\nclass Enemy {}\nclass Boss {}\n\x60\x60\x60\n")
        d = self.lesson("m4/y2", "\x60\x60\x60csharp\nclass Boss {}\n\x60\x60\x60\n")
        e = self.lesson("m5/y1", "Объект — экземпляр.\n"
                        "\x60\x60\x60csharp\n// int ignored;\nfloat x;\n\x60\x60\x60\n")
        manifest = {"lessons": [{"file": p.relative_to(self.base).as_posix()} for p in (a, b, c, d, e)]}
        (self.base / "course2.json").write_text(json.dumps(manifest), encoding="utf-8")
        result = self.analysis([a, b, c, d, e])
        reused = result["lessons"][2]
        self.assertEqual(result["course_lessons"], ["m3/y1", "m2/y1", "m4/y1", "m4/y2", "m5/y1"])
        self.assertEqual([r["reinforced_concepts_count"] for r in result["lessons"]], [0, 0, 1, 1, 1])
        self.assertEqual([r["reinforced_unity_concepts_count"] for r in result["lessons"]], [0, 0, 1, 0, 0])
        self.assertEqual([c["id"] for c in reused["reinforced_concepts"]], ["class_objects"])
        self.assertEqual([c["id"] for c in reused["reinforced_unity_concepts"]], ["prefabs"])
        entries = {c["id"]: c for c in result["concept_timeline"]}
        self.assertEqual(entries["class_objects"]["reuse_lessons"], ["m4/y1", "m4/y2", "m5/y1"])
        self.assertEqual(entries["class_objects"]["reuse_count"], 3)
        self.assertEqual(entries["class_objects"]["last_reuse_lesson"], "m5/y1")
        self.assertEqual(entries["prefabs"]["reuse_lessons"], ["m4/y1"])
        self.assertEqual(entries["rigidbody_2d"]["reuse_lessons"], [])
        self.assertIsNone(entries["int"]["last_reuse_lesson"])
        self.assertEqual([c["id"] for c in result["concepts_without_repetition"]], ["int"])
        self.assertEqual(result["concepts_without_repetition"],
                         self.analysis([c])["concepts_without_repetition"])
        matrix = repetition_matrix(result)
        self.assertIn('scope="row">Класс, объект и экземпляр</th><td></td>', matrix)
        self.assertEqual(matrix.count('title="Введение"'), 3)
        self.assertEqual(matrix.count('title="Повторение"'), 3)

    def test_editor_introduction_is_separate_from_csharp(self):
        a = self.lesson("m4/y1", "### Шаг 1\nСделайте префаб. Добавьте \x60Rigidbody 2D\x60.\n")
        result = self.analysis([a])
        row = result["lessons"][0]
        self.assertEqual(row["new_concepts_count"], 0)
        ids = {c["id"] for c in row["new_unity_concepts"]}
        self.assertTrue({"prefabs", "rigidbody_2d"} <= ids)
        self.assertNotIn("rigidbody_3d", ids)
        self.assertEqual(row["unity_load"], sum(c["weight"] for c in row["new_unity_concepts"]))

    def test_declared_topics_escaped_pipes_missing_rows_and_diagnostics(self):
        path = self.base / "U2.md"
        self.assertEqual(declared_topics(path), {})
        path.write_text("| M5У2 | title | action | int, \x60&&\x60, \x60\\|\\|\x60, unknown | game |\n",
                        encoding="utf-8")
        self.assertEqual(declared_topics(path)["m5/y2"], ["int", "\x60&&\x60", "\x60||\x60", "unknown"])
        a = self.lesson("m5/y2", "\x60\x60\x60csharp\nint n;\nfloat f;\n\x60\x60\x60\n")
        b = self.lesson("m5/y3", "text\n")
        result = self.analysis([a, b])
        row = result["lessons"][0]
        self.assertIn("unknown", row["declared_topics_without_detected_concept"])
        self.assertIn("float", [c["id"] for c in row["detected_csharp_not_declared"]])
        self.assertFalse(result["lessons"][1]["declared_topics_available"])
        self.assertEqual(result["lessons"][1]["detected_csharp_not_declared"], [])

    def test_split_apis_and_string_escape_literals(self):
        a = self.lesson("m4/y1", "\x60\x60\x60csharp\n"
                        'string s = "line\\nnext";\n'
                        'Invoke(nameof(Fire), 1);\nInvokeRepeating(nameof(Fire), 1, 1);\n'
                        'rb.velocity = rb.linearVelocity;\nMathf.Sin(1);\nMathf.Abs(1);\n'
                        "void OnTriggerEnter2D(Collider2D c) { }\n\x60\x60\x60\n")
        row = measure(a)
        self.assertTrue({"escape_newline", "invoke", "invoke_repeating", "nameof", "mathf_sin",
                         "mathf", "velocity", "trigger_2d"} <= set(row["_uses"]))
        self.assertNotIn("trigger", row["_uses"])
        self.assertNotIn("linear_velocity", row["_uses"])


class CheckRuleSyntaxTests(unittest.TestCase):
    def test_button_build_scene_and_player_setting_rules(self):
        import analyze_lessons as al

        lines = ["```check", "rules:",
                 '  - onclick: { object: "RestartButton", target: "GameController", method: "Restart" }',
                 '  - onclick: { object: "RestartButton", target: "GameController" }',
                 '  - build_scene: "DinoGame"',
                 '  - build_scene: { name: "DinoGame", first: true }',
                 '  - build_scene: { name: "DinoGame", first: maybe }',
                 '  - player_setting: { name: "defaultScreenWidth", equals: 540, optional: true }',
                 '  - player_setting: { name: "defaultScreenHeight" }',
                 '  - field: { object: "Player", type: "ClickerGame", name: "clickClip", equals: any }',
                 '  - event: { object: "VolumeSlider", type: "Slider", name: "onValueChanged", target: "Audio", method: "SetVolume" }',
                 '  - event: { prefab: "Enemy", object: "Enemy", type: "Health", name: "onDeath", target: "Enemy", method: "Explode" }',
                 "```"]
        items = al.parse_rule_items(al.fenced_blocks(lines, "check")[0])
        errors = al.rule_errors(items)
        self.assertEqual(4, len(errors), errors)
        self.assertTrue(any("onclick without method" in e for e in errors))
        self.assertTrue(any("first must be true or false" in e for e in errors))
        self.assertTrue(any("player_setting without equals" in e for e in errors))
        self.assertTrue(items[5].optional)
        self.assertTrue(any("exactly one of object / prefab" in e for e in errors))

if __name__ == "__main__":
    unittest.main()
