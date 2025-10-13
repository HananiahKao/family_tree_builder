# test_family_tree.py
import unittest
from unittest.mock import patch, mock_open
import json
from pathlib import Path
import builtins

# Import the functions from your module
import main as ft  # assuming your code is in main.py


class TestFamilyTree(unittest.TestCase):
    def setUp(self):
        # Clear the global tree before each test
        ft.family_tree.clear()

    # --- Save/Load ---
    @patch("builtins.open", new_callable=mock_open)
    def test_save_tree(self, mock_file):
        ft.family_tree["Alice"] = {"children": [], "spouse": None, "gender": "female"}
        ft.save_tree()
        mock_file.assert_called_once_with(ft.TREE_FILE, "w", encoding="utf-8")
        handle = mock_file()
        handle.write.assert_called()  # at least ensure something was written

    @patch("builtins.open", new_callable=mock_open, read_data='{"Alice": {"children": [], "spouse": null, "gender": "female"}}')
    def test_load_tree(self, mock_file):
        tree = ft.load_tree()
        self.assertIn("Alice", tree)
        self.assertEqual(tree["Alice"]["gender"], "female")

    # --- Operations ---
    def test_add_person(self):
        ft.add_person("Bob")
        self.assertIn("Bob", ft.family_tree)
        self.assertEqual(ft.family_tree["Bob"]["children"], [])

    def test_add_child(self):
        ft.add_person("Parent")
        ft.add_person("Child")
        ft.add_child("Parent", "Child")
        self.assertIn("Child", ft.family_tree["Parent"]["children"])

    def test_add_spouse(self):
        ft.add_person("Alice")
        ft.add_person("Bob")
        ft.add_spouse("Alice", "Bob")
        self.assertEqual(ft.family_tree["Alice"]["spouse"], "Bob")
        self.assertEqual(ft.family_tree["Bob"]["spouse"], "Alice")

    def test_set_gender(self):
        ft.add_person("Charlie")
        ft.set_gender("Charlie", "male")
        self.assertEqual(ft.family_tree["Charlie"]["gender"], "male")

    # --- Guided Mode Helpers ---
    @patch.object(ft, "session")
    def test_guided_build_person_no_spouse(self, mock_session):
        mock_session.prompt.side_effect = ["Dana", "f", "n"]  # name, gender, add spouse? -> no
        name = ft.guided_build_person()
        self.assertIn(name, ft.family_tree)
        self.assertEqual(ft.family_tree[name]["gender"], "female")
        self.assertIsNone(ft.family_tree[name]["spouse"])

    @patch.object(ft, "session")
    def test_guided_build_person_with_spouse(self, mock_session):
        mock_session.prompt.side_effect = ["Eve", "f", "y", "Frank", "m"]  # Eve, gender, add spouse, Frank, gender
        name = ft.guided_build_person()
        self.assertIn("Eve", ft.family_tree)
        self.assertIn("Frank", ft.family_tree)
        self.assertEqual(ft.family_tree["Eve"]["spouse"], "Frank")
        self.assertEqual(ft.family_tree["Frank"]["spouse"], "Eve")

    # --- Display ---
    @patch("builtins.print")
    def test_print_tree(self, mock_print):
        ft.add_person("Alice")
        ft.add_person("Bob")
        ft.add_child("Alice", "Bob")
        ft.print_tree()
        mock_print.assert_called()  # at least something was printed

    # --- Spouse Pair Helper ---
    def test_add_spouse_pair(self):
        ft.add_person("Gina")
        ft.add_person("Harry")
        ft.add_spouse_pair("Gina", "Harry")
        self.assertEqual(ft.family_tree["Gina"]["spouse"], "Harry")
        self.assertEqual(ft.family_tree["Harry"]["spouse"], "Gina")


if __name__ == "__main__":
    unittest.main()
