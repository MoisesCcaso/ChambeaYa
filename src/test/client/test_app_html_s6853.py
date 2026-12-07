"""HTML accessibility unit tests for Web:S6853 in app.html (Issue #183)."""

from html.parser import HTMLParser
from pathlib import Path
import unittest


APP_HTML_PATH = (
    Path(__file__).resolve().parents[2]
    / "main"
    / "client"
    / "templates"
    / "app.html"
)


class _LabelInputParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.labels = []
        self.input_ids = set()

    def handle_starttag(self, tag, attrs):
        attr_dict = dict(attrs)
        if tag == "label":
            self.labels.append(attr_dict)
        elif tag in ("input", "select", "textarea") and "id" in attr_dict:
            self.input_ids.add(attr_dict["id"])


class TestAppHtmlLabelAssociationS6853(unittest.TestCase):
    """Checks that the label.search-field tag is explicitly bound with for='opportunity-search'."""

    def test_search_field_label_tiene_atributo_for_asociado_al_input(self):
        parser = _LabelInputParser()
        parser.feed(APP_HTML_PATH.read_text(encoding="utf-8"))

        search_labels = [
            lbl for lbl in parser.labels if lbl.get("class") == "search-field"
        ]
        self.assertEqual(len(search_labels), 1)
        self.assertEqual(search_labels[0].get("for"), "opportunity-search")
        self.assertIn("opportunity-search", parser.input_ids)

    def test_profile_tag_inputs_have_associated_labels(self):
        parser = _LabelInputParser()
        parser.feed(APP_HTML_PATH.read_text(encoding="utf-8"))

        label_targets = {label.get("for") for label in parser.labels}
        for input_id in ("skill-input", "education-input"):
            with self.subTest(input_id=input_id):
                self.assertIn(input_id, parser.input_ids)
                self.assertIn(input_id, label_targets)


if __name__ == "__main__":
    unittest.main()
