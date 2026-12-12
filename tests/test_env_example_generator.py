import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env_example_generator import check_example, generate_example, parse_keys

SAMPLE = """# Database
DATABASE_URL=postgres://user:s3cr3t@host:5432/db
export API_KEY="sk-live-1234567890"

# Feature flags
DEBUG=true
EMPTY=
DATABASE_URL=postgres://duplicate-should-not-appear
this line is not an assignment s3cr3t
"""


class GenerateTests(unittest.TestCase):
    def test_values_never_copied(self):
        out = generate_example(SAMPLE)
        self.assertNotIn("s3cr3t", out)
        self.assertNotIn("sk-live", out)
        self.assertNotIn("true", out)

    def test_structure_preserved(self):
        out = generate_example(SAMPLE)
        self.assertIn("# Database", out)
        self.assertIn("DATABASE_URL=\n", out)
        self.assertIn("export API_KEY=\n", out)
        self.assertIn("DEBUG=\n", out)
        self.assertIn("EMPTY=\n", out)

    def test_duplicate_key_once_and_junk_dropped(self):
        out = generate_example(SAMPLE)
        self.assertEqual(out.count("DATABASE_URL="), 1)
        self.assertNotIn("not an assignment", out)

    def test_placeholder(self):
        out = generate_example("A=1\nB=2\n", placeholder="changeme")
        self.assertEqual(out, "A=changeme\nB=changeme\n")

    def test_empty_input(self):
        self.assertEqual(generate_example(""), "")
        self.assertEqual(generate_example("\n\n"), "")

    def test_value_with_equals_and_spaces(self):
        out = generate_example("TOKEN=abc=def ghi\n")
        self.assertEqual(out, "TOKEN=\n")


class ParseAndCheckTests(unittest.TestCase):
    def test_parse_keys_order_and_dedup(self):
        self.assertEqual(
            parse_keys(SAMPLE),
            ["DATABASE_URL", "API_KEY", "DEBUG", "EMPTY"],
        )

    def test_check_ok(self):
        missing, extra = check_example("A=1\nB=2\n", "B=\nA=\n")
        self.assertEqual((missing, extra), ([], []))

    def test_check_missing_and_extra(self):
        missing, extra = check_example("A=1\nB=2\n", "A=\nC=\n")
        self.assertEqual(missing, ["B"])
        self.assertEqual(extra, ["C"])


if __name__ == "__main__":
    unittest.main()
