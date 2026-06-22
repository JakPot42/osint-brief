import unittest
from unittest.mock import MagicMock, patch
import xml.etree.ElementTree as ET


class TestNewsSearch(unittest.TestCase):
    def _mock_response(self, data):
        m = MagicMock()
        m.raise_for_status.return_value = None
        m.json.return_value = data
        return m

    @patch("osint_brief.sources.news.requests.get")
    def test_happy_path_returns_results(self, mock_get):
        mock_get.return_value = self._mock_response({
            "articles": [
                {"title": "Article One", "url": "https://a.com", "seendate": "20260601T120000Z", "domain": "a.com"},
                {"title": "Article Two", "url": "https://b.com", "seendate": "20260602T120000Z", "domain": "b.com"},
            ]
        })
        from osint_brief.sources.news import search
        results = search("test query")
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0].title, "Article One")
        self.assertEqual(results[0].source_type, "news")
        self.assertEqual(results[0].url, "https://a.com")

    @patch("osint_brief.sources.news.requests.get")
    def test_empty_articles_returns_empty_list(self, mock_get):
        mock_get.return_value = self._mock_response({"articles": []})
        from osint_brief.sources.news import search
        self.assertEqual(search("test"), [])

    @patch("osint_brief.sources.news.requests.get")
    def test_network_error_returns_empty_list(self, mock_get):
        mock_get.side_effect = Exception("timeout")
        from osint_brief.sources.news import search
        self.assertEqual(search("test"), [])

    @patch("osint_brief.sources.news.requests.get")
    def test_blank_title_is_skipped(self, mock_get):
        mock_get.return_value = self._mock_response({
            "articles": [
                {"title": "", "url": "https://x.com", "seendate": "20260601T120000Z"},
                {"title": "Valid", "url": "https://y.com", "seendate": "20260601T120000Z"},
            ]
        })
        from osint_brief.sources.news import search
        results = search("test")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "Valid")

    @patch("osint_brief.sources.news.requests.get")
    def test_missing_articles_key_returns_empty(self, mock_get):
        mock_get.return_value = self._mock_response({"status": "ok"})
        from osint_brief.sources.news import search
        self.assertEqual(search("test"), [])


class TestArxivSearch(unittest.TestCase):
    _ATOM_NS = "http://www.w3.org/2005/Atom"

    def _make_atom(self, entries):
        root = ET.Element(f"{{{self._ATOM_NS}}}feed")
        for e in entries:
            entry = ET.SubElement(root, f"{{{self._ATOM_NS}}}entry")
            for tag, text in e.items():
                el = ET.SubElement(entry, f"{{{self._ATOM_NS}}}{tag}")
                el.text = text
        return ET.tostring(root, encoding="unicode")

    @patch("osint_brief.sources.arxiv.requests.get")
    def test_happy_path_parses_title_and_url(self, mock_get):
        mock_get.return_value.raise_for_status.return_value = None
        mock_get.return_value.text = self._make_atom([
            {"title": "Paper Alpha", "summary": "Abstract text.", "id": "https://arxiv.org/abs/1234", "published": "2026-05-01T00:00:00Z"},
        ])
        from osint_brief.sources.arxiv import search
        results = search("quantum computing")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "Paper Alpha")
        self.assertEqual(results[0].source_type, "arxiv")
        self.assertEqual(results[0].date, "2026-05-01")

    @patch("osint_brief.sources.arxiv.requests.get")
    def test_empty_feed_returns_empty_list(self, mock_get):
        mock_get.return_value.raise_for_status.return_value = None
        mock_get.return_value.text = self._make_atom([])
        from osint_brief.sources.arxiv import search
        self.assertEqual(search("test"), [])

    @patch("osint_brief.sources.arxiv.requests.get")
    def test_network_error_returns_empty_list(self, mock_get):
        mock_get.side_effect = Exception("timeout")
        from osint_brief.sources.arxiv import search
        self.assertEqual(search("test"), [])

    @patch("osint_brief.sources.arxiv.requests.get")
    def test_malformed_xml_returns_empty_list(self, mock_get):
        mock_get.return_value.raise_for_status.return_value = None
        mock_get.return_value.text = "<not valid xml>><<"
        from osint_brief.sources.arxiv import search
        self.assertEqual(search("test"), [])

    @patch("osint_brief.sources.arxiv.requests.get")
    def test_date_truncated_to_10_chars(self, mock_get):
        mock_get.return_value.raise_for_status.return_value = None
        mock_get.return_value.text = self._make_atom([
            {"title": "X", "summary": "S", "id": "https://arxiv.org/abs/99", "published": "2026-03-15T08:30:00Z"},
        ])
        from osint_brief.sources.arxiv import search
        results = search("x")
        self.assertEqual(results[0].date, "2026-03-15")


class TestPatentsSearch(unittest.TestCase):
    def _mock_response(self, data):
        m = MagicMock()
        m.raise_for_status.return_value = None
        m.json.return_value = data
        return m

    @patch("osint_brief.sources.patents.requests.get")
    def test_happy_path_returns_results(self, mock_get):
        mock_get.return_value = self._mock_response({
            "patents": [
                {"patent_id": "12345678", "patent_title": "Radar System", "patent_date": "2025-06-01", "assignees": [{"assignee_organization": "Raytheon"}]},
            ]
        })
        from osint_brief.sources.patents import search
        results = search("radar")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "Radar System")
        self.assertEqual(results[0].source_type, "patents")
        self.assertIn("Raytheon", results[0].snippet)
        self.assertIn("12345678", results[0].url)

    @patch("osint_brief.sources.patents.requests.get")
    def test_empty_patents_returns_empty_list(self, mock_get):
        mock_get.return_value = self._mock_response({"patents": []})
        from osint_brief.sources.patents import search
        self.assertEqual(search("test"), [])

    @patch("osint_brief.sources.patents.requests.get")
    def test_network_error_returns_empty_list(self, mock_get):
        mock_get.side_effect = Exception("timeout")
        from osint_brief.sources.patents import search
        self.assertEqual(search("test"), [])

    @patch("osint_brief.sources.patents.requests.get")
    def test_blank_title_skipped(self, mock_get):
        mock_get.return_value = self._mock_response({
            "patents": [
                {"patent_id": "111", "patent_title": "", "patent_date": "2025-01-01", "assignees": []},
                {"patent_id": "222", "patent_title": "Real Patent", "patent_date": "2025-01-02", "assignees": []},
            ]
        })
        from osint_brief.sources.patents import search
        results = search("test")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "Real Patent")

    @patch("osint_brief.sources.patents.requests.get")
    def test_no_assignees_shows_empty_snippet(self, mock_get):
        mock_get.return_value = self._mock_response({
            "patents": [{"patent_id": "333", "patent_title": "No Assignee Patent", "patent_date": "2025-01-01", "assignees": []}]
        })
        from osint_brief.sources.patents import search
        results = search("test")
        self.assertEqual(results[0].snippet, "")


class TestSecSearch(unittest.TestCase):
    def _mock_response(self, data):
        m = MagicMock()
        m.raise_for_status.return_value = None
        m.json.return_value = data
        return m

    @patch("osint_brief.sources.sec.requests.get")
    def test_happy_path_returns_results(self, mock_get):
        mock_get.return_value = self._mock_response({
            "hits": {
                "hits": [
                    {"_source": {"entity_name": "ACME CORP", "form_type": "10-K", "file_date": "2026-01-15", "description": "Annual report"}}
                ]
            }
        })
        from osint_brief.sources.sec import search
        results = search("ACME")
        self.assertEqual(len(results), 1)
        self.assertIn("ACME CORP", results[0].title)
        self.assertIn("10-K", results[0].title)
        self.assertEqual(results[0].source_type, "sec")

    @patch("osint_brief.sources.sec.requests.get")
    def test_empty_hits_returns_empty_list(self, mock_get):
        mock_get.return_value = self._mock_response({"hits": {"hits": []}})
        from osint_brief.sources.sec import search
        self.assertEqual(search("test"), [])

    @patch("osint_brief.sources.sec.requests.get")
    def test_network_error_returns_empty_list(self, mock_get):
        mock_get.side_effect = Exception("timeout")
        from osint_brief.sources.sec import search
        self.assertEqual(search("test"), [])

    @patch("osint_brief.sources.sec.requests.get")
    def test_blank_entity_name_with_form_type_still_creates_title(self, mock_get):
        mock_get.return_value = self._mock_response({
            "hits": {
                "hits": [
                    {"_source": {"entity_name": "", "form_type": "8-K", "file_date": "2026-03-01", "description": ""}}
                ]
            }
        })
        from osint_brief.sources.sec import search
        results = search("test")
        self.assertEqual(len(results), 1)
        self.assertIn("8-K", results[0].title)

    @patch("osint_brief.sources.sec.requests.get")
    def test_missing_hits_key_returns_empty(self, mock_get):
        mock_get.return_value = self._mock_response({"total": 0})
        from osint_brief.sources.sec import search
        self.assertEqual(search("test"), [])


class TestGithubSearch(unittest.TestCase):
    def _mock_response(self, data):
        m = MagicMock()
        m.raise_for_status.return_value = None
        m.json.return_value = data
        return m

    @patch("osint_brief.sources.github.requests.get")
    def test_happy_path_returns_results(self, mock_get):
        mock_get.return_value = self._mock_response({
            "items": [
                {"full_name": "org/repo", "description": "A great tool", "language": "Python", "stargazers_count": 1234, "html_url": "https://github.com/org/repo", "pushed_at": "2026-06-01T10:00:00Z"},
            ]
        })
        from osint_brief.sources.github import search
        results = search("great tool")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "org/repo")
        self.assertEqual(results[0].source_type, "github")
        self.assertIn("★1,234", results[0].snippet)
        self.assertEqual(results[0].date, "2026-06-01")

    @patch("osint_brief.sources.github.requests.get")
    def test_empty_items_returns_empty_list(self, mock_get):
        mock_get.return_value = self._mock_response({"items": []})
        from osint_brief.sources.github import search
        self.assertEqual(search("test"), [])

    @patch("osint_brief.sources.github.requests.get")
    def test_network_error_returns_empty_list(self, mock_get):
        mock_get.side_effect = Exception("timeout")
        from osint_brief.sources.github import search
        self.assertEqual(search("test"), [])

    @patch("osint_brief.sources.github.requests.get")
    def test_null_description_handled(self, mock_get):
        mock_get.return_value = self._mock_response({
            "items": [
                {"full_name": "org/nodesc", "description": None, "language": "Go", "stargazers_count": 50, "html_url": "https://github.com/org/nodesc", "pushed_at": "2026-01-01T00:00:00Z"},
            ]
        })
        from osint_brief.sources.github import search
        results = search("test")
        self.assertEqual(len(results), 1)
        self.assertNotIn("None", results[0].snippet)

    @patch("osint_brief.sources.github.requests.get")
    def test_blank_full_name_skipped(self, mock_get):
        mock_get.return_value = self._mock_response({
            "items": [
                {"full_name": "", "description": "desc", "language": "Go", "stargazers_count": 10, "html_url": "", "pushed_at": ""},
                {"full_name": "real/repo", "description": "Real", "language": "Go", "stargazers_count": 10, "html_url": "https://github.com/real/repo", "pushed_at": "2026-01-01T00:00:00Z"},
            ]
        })
        from osint_brief.sources.github import search
        results = search("test")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].title, "real/repo")


if __name__ == "__main__":
    unittest.main()
