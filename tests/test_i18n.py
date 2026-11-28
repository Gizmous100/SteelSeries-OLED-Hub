import unittest
from unittest.mock import patch

from src import i18n
from src.SettingsWindow import SettingsGUI
from tests.settings_strings import collect_settings_strings


class TestSettingsTranslations(unittest.TestCase):
    def setUp(self):
        self.strings = collect_settings_strings()

    def test_every_settings_text_is_translated(self):
        missing = []
        for text in sorted(self.strings - i18n.NEUTRAL):
            entry = i18n.TRANSLATIONS.get(text)
            if not entry:
                missing.append(text)
                continue
            for lang in i18n.SUPPORTED_LANGUAGES[1:]:
                if not (entry.get(lang) or "").strip():
                    missing.append("%s [%s]" % (text, lang))
        self.assertEqual(missing, [], "untranslated Settings texts")

    def test_placeholders_match(self):
        bad = []
        for text, entry in i18n.TRANSLATIONS.items():
            expected = i18n.placeholders(text)
            for lang, translated in entry.items():
                if i18n.placeholders(translated) != expected:
                    bad.append("%s [%s]" % (text[:50], lang))
        self.assertEqual(bad, [])

    def test_no_unused_entries(self):
        self.assertEqual(sorted(set(i18n.TRANSLATIONS) - self.strings), [])

    def test_dropdown_labels_stay_unique(self):
        groups = [
            list(SettingsGUI.VIEW_LABELS.values()),
            list(SettingsGUI.PROFILE_MODES),
        ] + [list(mapping) for mapping in SettingsGUI.DROPDOWN_MAPS.values()]
        for lang in i18n.SUPPORTED_LANGUAGES:
            for labels in groups:
                translated = [i18n.translate(label, lang) for label in labels]
                self.assertEqual(len(set(translated)), len(translated), (lang, translated))

    def test_translate_and_language_resolution(self):
        self.assertEqual(i18n.translate("Settings saved!", "PL"), "Ustawienia zapisane!")
        self.assertEqual(i18n.translate("Found {count} profiles in SteelSeries GG.", "DE", count=3),
                         "3 Profile in SteelSeries GG gefunden.")
        self.assertEqual(i18n.translate("Not in the table", "FR"), "Not in the table")
        self.assertEqual(i18n.translate("Update to v{version}", "EN", version="1.56"), "Update to v1.56")
        self.assertEqual(i18n.resolve_language("pl"), "PL")
        with patch.object(i18n, "windows_ui_language", return_value="DE"):
            self.assertEqual(i18n.resolve_language("Auto"), "DE")
            self.assertEqual(i18n.resolve_language("XX"), "DE")


if __name__ == "__main__":
    unittest.main()
