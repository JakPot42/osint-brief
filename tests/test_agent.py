import json
import unittest
from unittest.mock import MagicMock, patch

from osint_brief.models import OsintBrief, RawResult, ToolCall


def _make_msg(text: str) -> MagicMock:
    m = MagicMock()
    m.content = [MagicMock(text=text)]
    return m


def _raw(title: str = "Result") -> RawResult:
    return RawResult("news", title, "snippet", "https://example.com", "2026-01-01")


def _decision_json(**kwargs) -> str:
    return json.dumps({"action": "search", "tool": "search_news", "query": "test q", "rationale": "why", **kwargs})


_SYNTH_JSON = json.dumps({
    "executive_summary": "Summary text.",
    "key_findings": [
        {"text": "Finding one.", "confidence": "HIGH", "basis": "Two sources.", "sources": ["https://a.com"]},
        {"text": "Finding two.", "confidence": "LOW", "basis": "One source.", "sources": []},
    ],
    "gaps": ["Gap A", "Gap B"],
    "assessment": "Assessment paragraph.",
})

_MOCK_NEWS_RESULTS = [_raw("News A"), _raw("News B")]
_MOCK_EMPTY: list = []


class TestDecideNext(unittest.TestCase):
    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_returns_search_decision(self, MockClient):
        client = MockClient.return_value
        client.messages.create.return_value = _make_msg(_decision_json())
        from osint_brief.agent import _decide_next
        result = _decide_next(client, "Target", [], 8)
        self.assertEqual(result["action"], "search")
        self.assertEqual(result["tool"], "search_news")

    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_returns_synthesize_decision(self, MockClient):
        client = MockClient.return_value
        client.messages.create.return_value = _make_msg(json.dumps({"action": "synthesize", "rationale": "done"}))
        from osint_brief.agent import _decide_next
        result = _decide_next(client, "Target", [], 1)
        self.assertEqual(result["action"], "synthesize")

    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_strips_markdown_code_fence(self, MockClient):
        client = MockClient.return_value
        wrapped = "```json\n" + _decision_json() + "\n```"
        client.messages.create.return_value = _make_msg(wrapped)
        from osint_brief.agent import _decide_next
        result = _decide_next(client, "Target", [], 5)
        self.assertEqual(result["action"], "search")

    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_invalid_json_raises(self, MockClient):
        client = MockClient.return_value
        client.messages.create.return_value = _make_msg("not json at all")
        from osint_brief.agent import _decide_next
        with self.assertRaises(Exception):
            _decide_next(client, "Target", [], 5)


class TestSynthesize(unittest.TestCase):
    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_returns_parsed_dict(self, MockClient):
        client = MockClient.return_value
        client.messages.create.return_value = _make_msg(_SYNTH_JSON)
        tc = ToolCall(1, "search_news", "test", "why", [_raw()])
        from osint_brief.agent import _synthesize
        result = _synthesize(client, "Target", [tc])
        self.assertEqual(result["executive_summary"], "Summary text.")
        self.assertEqual(len(result["key_findings"]), 2)

    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_strips_code_fence_in_synthesis(self, MockClient):
        client = MockClient.return_value
        client.messages.create.return_value = _make_msg("```json\n" + _SYNTH_JSON + "\n```")
        tc = ToolCall(1, "search_news", "test", "why", [_raw()])
        from osint_brief.agent import _synthesize
        result = _synthesize(client, "Target", [tc])
        self.assertIn("executive_summary", result)


class TestRunAgent(unittest.TestCase):
    @patch("osint_brief.agent.TOOLS")
    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_search_then_synthesize(self, MockClient, mock_tools):
        client = MockClient.return_value
        mock_tools.__contains__ = lambda self, k: k == "search_news"
        mock_tools.__getitem__ = lambda self, k: (lambda q: _MOCK_NEWS_RESULTS)

        client.messages.create.side_effect = [
            _make_msg(_decision_json()),   # decide: search_news
            _make_msg(json.dumps({"action": "synthesize", "rationale": "done"})),  # decide: synthesize
            _make_msg(_SYNTH_JSON),        # synthesis
        ]

        from osint_brief.agent import run_agent
        result = run_agent("Palantir", max_calls=8, api_key="fake-key")
        self.assertIsInstance(result, OsintBrief)
        self.assertEqual(result.tool_calls_used, 1)
        self.assertEqual(result.total_raw_results, 2)
        self.assertEqual(len(result.key_findings), 2)

    @patch("osint_brief.agent.TOOLS")
    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_max_calls_stops_loop(self, MockClient, mock_tools):
        client = MockClient.return_value
        mock_tools.__contains__ = lambda self, k: k == "search_news"
        mock_tools.__getitem__ = lambda self, k: (lambda q: [_raw()])

        # Always say "search" — loop must stop at max_calls=2
        search_decision = _make_msg(_decision_json(query="query one"))
        search_decision2 = _make_msg(_decision_json(query="query two"))
        client.messages.create.side_effect = [
            search_decision,
            search_decision2,
            _make_msg(_SYNTH_JSON),  # synthesis
        ]

        from osint_brief.agent import run_agent
        result = run_agent("Target", max_calls=2, api_key="fake-key")
        self.assertEqual(result.tool_calls_used, 2)

    @patch("osint_brief.agent.TOOLS")
    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_duplicate_query_skipped(self, MockClient, mock_tools):
        client = MockClient.return_value
        mock_tools.__contains__ = lambda self, k: k == "search_news"
        call_count = {"n": 0}
        def fake_search(q):
            call_count["n"] += 1
            return [_raw()]
        mock_tools.__getitem__ = lambda self, k: fake_search

        # Same query twice, then synthesize
        dup_query = _decision_json(query="same query")
        client.messages.create.side_effect = [
            _make_msg(dup_query),
            _make_msg(dup_query),  # duplicate — should be skipped
            _make_msg(json.dumps({"action": "synthesize", "rationale": "done"})),
            _make_msg(_SYNTH_JSON),
        ]

        from osint_brief.agent import run_agent
        result = run_agent("Target", max_calls=8, api_key="fake-key")
        self.assertEqual(call_count["n"], 1)  # tool only called once
        self.assertEqual(result.tool_calls_used, 1)

    @patch("osint_brief.agent.TOOLS")
    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_unknown_tool_skipped(self, MockClient, mock_tools):
        client = MockClient.return_value
        mock_tools.__contains__ = lambda self, k: False  # no tools match

        client.messages.create.side_effect = [
            _make_msg(_decision_json(tool="nonexistent_tool")),
            _make_msg(json.dumps({"action": "synthesize", "rationale": "done"})),
            _make_msg(_SYNTH_JSON),
        ]

        from osint_brief.agent import run_agent
        result = run_agent("Target", max_calls=8, api_key="fake-key")
        self.assertEqual(result.tool_calls_used, 0)

    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_empty_history_returns_no_intel_brief(self, MockClient):
        client = MockClient.return_value
        # Claude always raises → loop exits with empty history
        client.messages.create.side_effect = Exception("API error")

        from osint_brief.agent import run_agent
        result = run_agent("Target", max_calls=8, api_key="fake-key")
        self.assertEqual(result.tool_calls_used, 0)
        self.assertEqual(result.key_findings, [])
        self.assertIn("No intelligence", result.executive_summary)

    @patch("osint_brief.agent.TOOLS")
    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_callback_invoked_per_tool_call(self, MockClient, mock_tools):
        client = MockClient.return_value
        mock_tools.__contains__ = lambda self, k: k == "search_news"
        mock_tools.__getitem__ = lambda self, k: (lambda q: [_raw(), _raw()])

        client.messages.create.side_effect = [
            _make_msg(_decision_json()),
            _make_msg(json.dumps({"action": "synthesize", "rationale": "done"})),
            _make_msg(_SYNTH_JSON),
        ]

        calls = []
        def capture(tool, query, count):
            calls.append((tool, query, count))

        from osint_brief.agent import run_agent
        run_agent("Target", max_calls=8, api_key="fake-key", on_tool_call=capture)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], "search_news")
        self.assertEqual(calls[0][2], 2)

    @patch("osint_brief.agent.TOOLS")
    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_synthesis_failure_returns_partial_brief(self, MockClient, mock_tools):
        client = MockClient.return_value
        mock_tools.__contains__ = lambda self, k: k == "search_news"
        mock_tools.__getitem__ = lambda self, k: (lambda q: [_raw()])

        client.messages.create.side_effect = [
            _make_msg(_decision_json()),
            _make_msg(json.dumps({"action": "synthesize", "rationale": "done"})),
            MagicMock(content=[MagicMock(text="not valid json {{{")]),  # synthesis breaks
        ]

        from osint_brief.agent import run_agent
        result = run_agent("Target", max_calls=8, api_key="fake-key")
        self.assertEqual(result.tool_calls_used, 1)
        self.assertIn("Synthesis failed", result.executive_summary)

    @patch("osint_brief.agent.TOOLS")
    @patch("osint_brief.agent.anthropic.Anthropic")
    def test_findings_with_empty_text_excluded(self, MockClient, mock_tools):
        client = MockClient.return_value
        mock_tools.__contains__ = lambda self, k: k == "search_news"
        mock_tools.__getitem__ = lambda self, k: (lambda q: [_raw()])

        synth_with_empty = json.dumps({
            "executive_summary": "Summary.",
            "key_findings": [
                {"text": "", "confidence": "HIGH", "basis": "Ignored.", "sources": []},
                {"text": "Real finding.", "confidence": "MEDIUM", "basis": "Source.", "sources": []},
            ],
            "gaps": [],
            "assessment": "Assessment.",
        })

        client.messages.create.side_effect = [
            _make_msg(_decision_json()),
            _make_msg(json.dumps({"action": "synthesize", "rationale": "done"})),
            _make_msg(synth_with_empty),
        ]

        from osint_brief.agent import run_agent
        result = run_agent("Target", max_calls=8, api_key="fake-key")
        self.assertEqual(len(result.key_findings), 1)
        self.assertEqual(result.key_findings[0].text, "Real finding.")


class TestFormatHistory(unittest.TestCase):
    def test_empty_history(self):
        from osint_brief.agent import _format_history
        self.assertEqual(_format_history([]), "No searches conducted yet.")

    def test_single_entry(self):
        from osint_brief.agent import _format_history
        tc = ToolCall(1, "search_news", "my query", "why", [_raw("Title A"), _raw("Title B")])
        result = _format_history([tc])
        self.assertIn("search_news", result)
        self.assertIn("my query", result)
        self.assertIn("Title A", result)

    def test_truncates_long_title(self):
        from osint_brief.agent import _format_history
        long_title = "X" * 100
        tc = ToolCall(1, "search_news", "q", "r", [_raw(long_title)])
        result = _format_history([tc])
        self.assertIn("X" * 70, result)
        self.assertNotIn("X" * 80, result)


if __name__ == "__main__":
    unittest.main()
