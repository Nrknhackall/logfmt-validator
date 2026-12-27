import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from logfmt_audit import audit, main


class LogfmtAuditTests(unittest.TestCase):
    def test_unquoted_and_quoted_values(self):
        self.assertEqual(audit('level=info msg="hello world" path=/api status=200'), [])

    def test_escaped_quote(self):
        self.assertEqual(audit('msg="say \\"hi\\"" level=debug'), [])

    def test_duplicate_key(self):
        self.assertTrue(any("duplicate key" in item for item in audit("id=1 id=2")))

    def test_missing_equals_and_invalid_key(self):
        findings = audit("bare key=value\n_bad?=x\n")
        self.assertTrue(any("expected key=value" in item for item in findings))
        self.assertTrue(any("invalid key" in item for item in findings))

    def test_unterminated_and_misplaced_quote(self):
        self.assertTrue(any("unterminated" in item for item in audit('msg="unfinished')))
        self.assertTrue(any("quote must begin" in item for item in audit('msg=hello"world')))

    def test_unicode_line_separator_inside_quoted_value_is_not_a_record_break(self):
        self.assertEqual(audit('msg="first\u2028second" level=info\n'), [])

    def test_cli_json_and_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "app.log"
            path.write_text("key=value\n", encoding="utf-8")
            with patch("sys.stdout") as output:
                self.assertEqual(main([str(path), "--json"]), 0)
                self.assertTrue(json.loads("".join(call.args[0] for call in output.write.call_args_list))["valid"])
            self.assertEqual(main([str(Path(tmp) / "missing")]), 2)


if __name__ == "__main__":
    unittest.main()
