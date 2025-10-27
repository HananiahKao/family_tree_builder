# test_family_tree.py
import unittest
from unittest.mock import patch, mock_open
import json
from pathlib import Path
import builtins

# Import module
import main as ft


class TestFamilyTree(unittest.TestCase):
    def setUp(self):
        # Reset singleton tree instance
        if hasattr(ft, "_TREE_INSTANCE"):
            ft._TREE_INSTANCE = ft.FamilyTree()  # fresh tree

    # --- Save/Load ---
    @patch("builtins.open", new_callable=mock_open)
    def test_save_tree(self, mock_file):
        tree = ft.get_tree()
        tree.add_person("Alice")
        tree.set_gender("Alice", "female")
        tree.save()
        mock_file.assert_called_once_with(ft.TREE_FILE, "w", encoding="utf-8")
        handle = mock_file()
        handle.write.assert_called()  # at least ensure something was written

    @patch("builtins.open", new_callable=mock_open, read_data='{"Alice": {"children": [], "spouse": null, "gender": "female"}}')
    def test_load_tree(self, mock_file):
        tree = ft.get_tree()
        tree.load()
        self.assertIn("Alice", tree.tree)
        self.assertEqual(tree.tree["Alice"]["gender"], "female")

    # --- Operations ---
    def test_add_person(self):
        t = ft.get_tree()
        t.add_person("Bob")
        self.assertIn("Bob", t.tree)
        self.assertEqual(t.tree["Bob"]["children"], [])

    def test_add_child(self):
        t = ft.get_tree()
        t.add_person("Parent")
        t.add_person("Child")
        t.add_child("Parent", "Child")
        self.assertIn("Child", t.tree["Parent"]["children"])

    def test_add_spouse(self):
        t = ft.get_tree()
        t.add_person("Alice")
        t.add_person("Bob")
        t.add_spouse("Alice", "Bob")
        self.assertEqual(t.tree["Alice"]["spouse"], "Bob")
        self.assertEqual(t.tree["Bob"]["spouse"], "Alice")

    def test_set_gender(self):
        t = ft.get_tree()
        t.add_person("Charlie")
        t.set_gender("Charlie", "male")
        self.assertEqual(t.tree["Charlie"]["gender"], "male")

    # --- Guided Mode Helpers ---
    @patch.object(ft, "session")
    def test_guided_build_person_no_spouse(self, mock_session):
        mock_session.prompt.side_effect = ["Dana", "f", "n"]  # name, gender, add spouse? -> no
        builder = ft.GuidedBuilder(ft.get_tree(), mock_session)
        name = builder.build_person()
        t = ft.get_tree().tree
        self.assertIn(name, t)
        self.assertEqual(t[name]["gender"], "female")
        self.assertIsNone(t[name]["spouse"])

    @patch.object(ft, "session")
    def test_guided_build_person_with_spouse(self, mock_session):
        mock_session.prompt.side_effect = ["Eve", "f", "y", "Frank", "m"]
        builder = ft.GuidedBuilder(ft.get_tree(), mock_session)
        builder.build_person()
        t = ft.get_tree().tree
        self.assertIn("Eve", t)
        self.assertIn("Frank", t)
        self.assertEqual(t["Eve"]["spouse"], "Frank")
        self.assertEqual(t["Frank"]["spouse"], "Eve")

    # --- Display ---
    @patch("builtins.print")
    def test_print_tree(self, mock_print):
        t = ft.get_tree()
        t.add_person("Alice")
        t.add_person("Bob")
        t.add_child("Alice", "Bob")
        t.print_tree()
        mock_print.assert_called()  # at least something was printed

    # --- Spouse Pair Helper ---
    def test_add_spouse_pair(self):
        t = ft.get_tree()
        t.add_person("Gina")
        t.add_person("Harry")
        t.add_spouse("Gina", "Harry")
        self.assertEqual(t.tree["Gina"]["spouse"], "Harry")
        self.assertEqual(t.tree["Harry"]["spouse"], "Gina")


if __name__ == "__main__":
    unittest.main()
