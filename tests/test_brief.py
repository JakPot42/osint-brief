import io
import unittest

from rich.console import Console

from osint_brief.demo import get_demo_brief
from osint_brief.models import Finding, OsintBrief, RawResult, ToolCall


def _make_brief(**overrides) -> OsintBrief:
    defaults = dict(
        target="Test Target",
        prepared_at="2026-06-21 12:00 UTC",
        tool_calls_used=3,
        tool_calls_max=8,
        total_raw_results=10,
        executive_summary="Test summary sentence.",
        key_findings=[
            Finding("High finding.", "HIGH", "Two sources.", ["https://a.com"]),
            Finding("Medium finding.", "MEDIUM", "One source.", []),
            Finding("Low finding.", "LOW", "Inferred.", []),
        ],
        gaps=["Gap one.", "Gap two."],
        assessment="Assessment paragraph one.\n\nAssessment paragraph two.",
        source_log=[
            ToolCall(1, "search_news", "test query", "starting with news", [RawResult("news", "Article", "", "https://x.com")]),
        ],
    )
    defaults.update(overrides)
    return OsintBrief(**defaults)


def _render_to_str(brief: OsintBrief, demo: bool = False) -> str:
    buf = io.StringIO()
    console = Console(file=buf, force_terminal=False, highlight=False, legacy_windows=False)
    from osint_brief.brief import render
    render(brief, console, demo=demo)
    return buf.getvalue()


class TestBriefRender(unittest.TestCase):
    def test_target_name_appears_in_output(self):
        out = _render_to_str(_make_brief(target="Anduril Industries"))
        self.assertIn("ANDURIL INDUSTRIES", out)

    def test_executive_summary_appears(self):
        out = _render_to_str(_make_brief())
        self.assertIn("Test summary sentence.", out)

    def test_key_finding_text_appears(self):
        out = _render_to_str(_make_brief())
        self.assertIn("High finding.", out)
        self.assertIn("Medium finding.", out)
        self.assertIn("Low finding.", out)

    def test_confidence_labels_appear(self):
        out = _render_to_str(_make_brief())
        self.assertIn("HIGH", out)
        self.assertIn("MEDIUM", out)
        self.assertIn("LOW", out)

    def test_gaps_appear(self):
        out = _render_to_str(_make_brief())
        self.assertIn("Gap one.", out)
        self.assertIn("Gap two.", out)

    def test_assessment_appears(self):
        out = _render_to_str(_make_brief())
        self.assertIn("Assessment paragraph one.", out)

    def test_source_log_shows_tool_and_query(self):
        out = _render_to_str(_make_brief())
        self.assertIn("search_news", out)
        self.assertIn("test query", out)

    def test_demo_watermark_shown_when_demo_true(self):
        out = _render_to_str(_make_brief(), demo=True)
        self.assertIn("DEMO", out)

    def test_demo_watermark_absent_when_demo_false(self):
        out = _render_to_str(_make_brief(), demo=False)
        self.assertNotIn("DEMO DATA", out)

    def test_empty_findings_does_not_crash(self):
        out = _render_to_str(_make_brief(key_findings=[]))
        self.assertIn("EXECUTIVE SUMMARY", out)

    def test_empty_gaps_does_not_crash(self):
        out = _render_to_str(_make_brief(gaps=[]))
        self.assertIn("GAPS IN KNOWLEDGE", out)

    def test_source_with_url_shows_url(self):
        out = _render_to_str(_make_brief())
        self.assertIn("https://a.com", out)

    def test_prepared_at_appears(self):
        out = _render_to_str(_make_brief())
        self.assertIn("2026-06-21", out)

    def test_tool_calls_ratio_appears(self):
        out = _render_to_str(_make_brief(tool_calls_used=3, tool_calls_max=8))
        self.assertIn("3", out)
        self.assertIn("8", out)


class TestDemoBrief(unittest.TestCase):
    def test_returns_osint_brief_instance(self):
        brief = get_demo_brief()
        self.assertIsInstance(brief, OsintBrief)

    def test_has_key_findings(self):
        brief = get_demo_brief()
        self.assertGreater(len(brief.key_findings), 0)

    def test_confidence_values_are_valid(self):
        brief = get_demo_brief()
        valid = {"HIGH", "MEDIUM", "LOW"}
        for f in brief.key_findings:
            self.assertIn(f.confidence, valid)

    def test_has_gaps(self):
        brief = get_demo_brief()
        self.assertGreater(len(brief.gaps), 0)

    def test_covers_multiple_source_types(self):
        brief = get_demo_brief()
        source_types = {r.source_type for tc in brief.source_log for r in tc.results}
        self.assertGreaterEqual(len(source_types), 3)

    def test_demo_renders_without_error(self):
        brief = get_demo_brief()
        buf = io.StringIO()
        console = Console(file=buf, force_terminal=False, highlight=False, legacy_windows=False)
        from osint_brief.brief import render
        render(brief, console, demo=True)
        out = buf.getvalue()
        self.assertIn("PALANTIR TECHNOLOGIES", out)
        self.assertIn("DEMO", out)


if __name__ == "__main__":
    unittest.main()
