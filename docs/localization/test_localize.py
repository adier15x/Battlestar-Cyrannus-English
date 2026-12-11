"""Regression tests for the sprite-safe text projection and save replacements."""
import unittest

from localize import changes, slots, verify_log_headings


class TextProjectionTests(unittest.TestCase):
    def test_internal_references_and_amounts_stay_unchanged(self):
        original = '''mission "BSG Operacion Uno"
	name "Operacion Uno"
	source "Puesto de Hera"
	cargo "Cilindros de ceramica" 2
	to offer
		has "BSG Operacion Cero: done"
	on offer
		conversation
			label iniciar
			"Bienvenida, <first>."
			choice
				"De acuerdo."
					goto iniciar
	on complete
		payment 60000
		message "internal message"
'''
        text = {"Operacion Uno": ("Operation One", "reviewed"), "Cilindros de ceramica": ("Ceramic Cylinders", "reviewed"),
                "Bienvenida, <first>.": ("Welcome, <first>.", "reviewed"), "De acuerdo.": ("Agreed.", "reviewed"),
                "internal message": ("This message is referenced by ID.", "reviewed")}
        records = slots(original, "data/example.txt", {}, set())
        expected = (original.replace('name "Operacion Uno"', 'name "Operation One"')
                    .replace('cargo "Cilindros de ceramica"', 'cargo "Ceramic Cylinders"')
                    .replace('"Bienvenida, <first>."', '"Welcome, <first>."')
                    .replace('"De acuerdo."', '"Agreed."'))
        self.assertEqual(changes(original, "data/example.txt", records, text), expected)

    def test_runtime_markers_cannot_change(self):
        original = 'news Bulletin\n\tmessage\n\t\tword\n\t\t\t"Fecha &[raw@mission year] ${term} <first>." 4\n'
        targets = {"Fecha &[raw@mission year] ${term} <first>.": (
            "Date &[raw@mission date] ${term} <first>.", "reviewed")}
        records = slots(original, "data/news.txt", {}, set())
        with self.assertRaisesRegex(ValueError, "substitution markers"):
            changes(original, "data/news.txt", records, targets)

    def test_display_alias_keeps_definition_and_links(self):
        original = 'system "Sector Cylon"\n\tlink "Umbral de Hera"\n'
        records = slots(original, "data/map.txt", {("system", "Sector Cylon"): "Cylon Sector"}, set())
        self.assertEqual(changes(original, "data/map.txt", records, {}),
                         'system "Sector Cylon"\n\t"display name" "Cylon Sector"\n\tlink "Umbral de Hera"\n')

    def test_ship_logs_keep_their_category_and_remove_matching_heading(self):
        original = ('mission One\n\ton complete\n\t\tlog "Cyrannus" "Informe" "Fin."\n'
                    '\t\tremove log "Cyrannus" "Informe"\n')
        records = slots(original, "data/one.txt", {}, set())
        text = {"Informe": ("Report", "reviewed"), "Fin.": ("Finished.", "reviewed")}
        self.assertEqual(changes(original, "data/one.txt", records, text),
                         original.replace('"Informe"', '"Report"').replace('"Fin."', '"Finished."'))


    def test_log_keys_cannot_merge_after_translation(self):
        source = '\tlog "Service" "Registro" "Uno."\n\tlog "Service" "Record" "Two."\n'
        with self.assertRaisesRegex(ValueError, "competing logbook headings"):
            verify_log_headings(source, "data/one.txt", {"Registro": ("Record", "reviewed")}, {})


if __name__ == "__main__":
    unittest.main()
