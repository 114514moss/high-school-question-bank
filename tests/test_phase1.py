"""Phase 1 static contract tests for the high-school question bank.

Pure standard-library unittest -- no Playwright, no server, no browser.

Rewriting app.js runtime logic in Python would only restate the code under
test, so phase 1 is verified structurally instead:

1. app.js must declare the review-v2 module surface: the "qbank_review_v2"
   storage key, the scheduleReview / buildSearchableText / selfGradeWrong /
   buildBackup / restoreBackup functions, and question-level event
   delegation via closest('[data-question]').
2. Every sample_bank/*.json file must parse as JSON; every question must
   carry the required fields; ids must be unique across all files; and every
   single_choice question must use "A."-"D." option prefixes with an answer
   inside A-D.
3. docs/phase1-plan.md must contain the acceptance section ("## 验收") and
   mention the qbank_review_v2 module.

Run from the project root:

    python -m unittest tests.test_phase1 -v
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Fields every sample question must provide regardless of question type.
REQUIRED_FIELDS = ("id", "subject", "grade", "type", "title", "answer")

# Single-choice options must carry these prefixes, in this order.
OPTION_PREFIXES = ("A.", "B.", "C.", "D.")
VALID_SINGLE_ANSWERS = frozenset("ABCD")

# Snippets app.js must contain for the phase 1 review module.
APP_JS_REQUIRED_SNIPPETS = (
    "qbank_review_v2",
    "scheduleReview",
    "buildSearchableText",
    "selfGradeWrong",
    "buildBackup",
    "restoreBackup",
)

# Question click handling must go through event delegation on the card.
DATA_QUESTION_DELEGATION = re.compile(r"closest\(\s*['\"]\[data-question\]['\"]\s*\)")

# Snippets docs/phase1-plan.md must contain.
PLAN_REQUIRED_SNIPPETS = ("## 验收", "qbank_review_v2")


def read_text(path):
    """Read a UTF-8 (optionally BOM-prefixed) text file."""
    return path.read_text(encoding="utf-8-sig")


class AppJsStructureTest(unittest.TestCase):
    """app.js implements the phase 1 review module surface."""

    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / "app.js"
        cls.exists = cls.path.is_file()
        cls.source = read_text(cls.path) if cls.exists else ""

    def test_app_js_exists(self):
        self.assertTrue(self.exists, "app.js not found at project root")

    def test_required_symbols_present(self):
        self.assertTrue(self.exists, "app.js not found at project root")
        for snippet in APP_JS_REQUIRED_SNIPPETS:
            with self.subTest(snippet=snippet):
                # Custom message keeps the 60KB app.js source out of failure logs.
                self.assertTrue(snippet in self.source,
                                "app.js must define %r" % snippet)

    def test_question_click_uses_event_delegation(self):
        self.assertTrue(self.exists, "app.js not found at project root")
        self.assertTrue(
            DATA_QUESTION_DELEGATION.search(self.source) is not None,
            "question clicks must be delegated via closest('[data-question]')")


class SampleBankDataTest(unittest.TestCase):
    """sample_bank/*.json data contract."""

    @classmethod
    def setUpClass(cls):
        cls.bank_dir = ROOT / "sample_bank"
        cls.files = sorted(cls.bank_dir.glob("*.json")) if cls.bank_dir.is_dir() else []
        # name -> parsed JSON, or the Exception raised while parsing.
        cls.parsed = {}
        # (file name, question index, question dict) for every well-formed entry.
        cls.questions = []
        # (file name, question index, message) for structural problems.
        cls.problems = []
        for path in cls.files:
            try:
                data = read_text(path)
                cls.parsed[path.name] = json.loads(data)
            except Exception as exc:  # noqa: BLE001 - any parse error is a failure
                cls.parsed[path.name] = exc
                continue
            for index, question in enumerate(cls._iter_questions(cls.parsed[path.name], path.name)):
                if isinstance(question, dict):
                    cls.questions.append((path.name, index, question))
                else:
                    cls.problems.append((path.name, index, "题目不是对象: %r" % (question,)))

    @staticmethod
    def _iter_questions(data, name):
        """Return questions from a list payload or a {"questions": [...]} payload."""
        if isinstance(data, list):
            return data
        if isinstance(data, dict) and isinstance(data.get("questions"), list):
            return data["questions"]
        raise ValueError("顶层结构应为题目数组或 questions 包装: %s" % name)

    # -- container level ---------------------------------------------------

    def test_bank_dir_exists(self):
        self.assertTrue(self.bank_dir.is_dir(), "sample_bank/ directory not found")

    def test_json_files_present(self):
        self.assertTrue(self.bank_dir.is_dir(), "sample_bank/ directory not found")
        self.assertTrue(self.files, "sample_bank/ contains no *.json files")

    def test_all_files_parse_as_json(self):
        self.assertTrue(self.files, "sample_bank/ contains no *.json files")
        for name, result in self.parsed.items():
            with self.subTest(file=name):
                if isinstance(result, Exception):
                    self.fail("JSON 解析失败: %s (%r)" % (name, result))

    # -- question level ----------------------------------------------------

    def test_required_fields_present(self):
        self.assertTrue(self.questions, "no questions loaded from sample_bank/")
        for name, index, question in self.questions:
            for field in REQUIRED_FIELDS:
                with self.subTest(file=name, question=index, field=field):
                    value = question.get(field)
                    self.assertNotIn(value, (None, ""),
                                     "%s #%d: 缺少必填字段 %r" % (name, index, field))

    def test_structural_problems(self):
        self.assertFalse(
            self.problems,
            "sample_bank 结构问题: %s"
            % ("; ".join("%s #%s: %s" % p for p in self.problems),))

    def test_question_ids_unique_across_files(self):
        seen = {}
        duplicates = []
        for name, index, question in self.questions:
            qid = question.get("id")
            if qid is None:
                continue  # missing-id case is reported by test_required_fields
            if qid in seen:
                duplicates.append("%s (first seen in %s, again in %s #%d)"
                                  % (qid, seen[qid], name, index))
            else:
                seen[qid] = name
        self.assertFalse(duplicates, "题目 id 跨文件重复: %s" % "; ".join(duplicates))

    def test_single_choice_options_use_letter_prefixes(self):
        for name, index, question in self.questions:
            if question.get("type") != "single_choice":
                continue
            options = question.get("options")
            with self.subTest(file=name, question=index):
                if not isinstance(options, list) or len(options) < len(OPTION_PREFIXES):
                    self.fail("%s #%d: single_choice 题目 options 必须至少含 A-D 四个选项"
                              % (name, index))
                for option, prefix in zip(options, OPTION_PREFIXES):
                    if not isinstance(option, str) or not option.startswith(prefix):
                        self.fail("%s #%d: 选项 %r 缺少 %r 前缀" % (name, index, option, prefix))

    def test_single_choice_answer_within_a_to_d(self):
        for name, index, question in self.questions:
            if question.get("type") != "single_choice":
                continue
            with self.subTest(file=name, question=index):
                answer = question.get("answer")
                self.assertIn(
                    answer, VALID_SINGLE_ANSWERS,
                    "%s #%d: single_choice answer 必须为 A-D 之一, 得到 %r"
                    % (name, index, answer))


class Phase1PlanDocTest(unittest.TestCase):
    """docs/phase1-plan.md documents the phase 1 acceptance criteria."""

    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / "docs" / "phase1-plan.md"
        cls.exists = cls.path.is_file()
        cls.text = read_text(cls.path) if cls.exists else ""

    def test_plan_doc_exists(self):
        self.assertTrue(self.exists, "docs/phase1-plan.md not found")

    def test_required_snippets_present(self):
        self.assertTrue(self.exists, "docs/phase1-plan.md not found")
        for snippet in PLAN_REQUIRED_SNIPPETS:
            with self.subTest(snippet=snippet):
                self.assertIn(snippet, self.text,
                              "docs/phase1-plan.md must contain %r" % snippet)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
