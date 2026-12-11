import json
import tempfile
import unittest
from pathlib import Path

import enigma_theme as theme


class ThemeSettingsTest(unittest.TestCase):
    def test_defaults_to_system_and_round_trips(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sub" / "settings.json"
            self.assertEqual(theme.load_mode(path), "system")
            theme.save_mode("dark", path)
            self.assertEqual(theme.load_mode(path), "dark")
            path.write_text("not json", encoding="utf-8")
            self.assertEqual(theme.load_mode(path), "system")
            with self.assertRaises(ValueError):
                theme.save_mode("neon", path)

    def test_theme_file_is_monochrome(self):
        greys = json.dumps(json.loads(theme.THEME_FILE.read_text(encoding="utf-8")))
        for colour in ("#3B8ED0", "#1F6AA5", "green", "red"):
            self.assertNotIn(colour, greys)


if __name__ == "__main__":
    unittest.main()
