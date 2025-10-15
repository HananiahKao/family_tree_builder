# test_family_tree_error_handling.py
import unittest
from unittest.mock import patch
import main as ft


class TestFamilyTreeErrorHandling(unittest.TestCase):
    def setUp(self):
        ft.family_tree.clear()

    # --- Operations: missing arguments ---
    @patch("builtins.print")
    def test_add_person_no_name(self, mock_print):
        ft.add_person("")
        mock_print.assert_called_with("Usage: add NAME")

    @patch("builtins.print")
    def test_add_child_missing_args(self, mock_print):
        ft.add_child("", "")
        mock_print.assert_called_with("Usage: child PARENT CHILD")

    @patch("builtins.print")
    def test_add_child_nonexistent_people(self, mock_print):
        ft.add_person("Parent")
        ft.add_child("Parent", "NonExistentChild")
        mock_print.assert_called_with("Parent or child not found.")

    @patch("builtins.print")
    def test_add_spouse_missing_args(self, mock_print):
        ft.add_spouse("", "")
        mock_print.assert_called_with("Usage: spouse PERSON SPOUSE")

    @patch("builtins.print")
    def test_add_spouse_nonexistent_people(self, mock_print):
        ft.add_person("Alice")
        ft.add_spouse("Alice", "Bob")
        mock_print.assert_called_with("Both people must exist to set them as spouses.")

    @patch("builtins.print")
    def test_set_gender_missing_args(self, mock_print):
        ft.set_gender("", "")
        mock_print.assert_called_with("Usage: gender NAME male|female|other")

    @patch("builtins.print")
    def test_set_gender_nonexistent_person(self, mock_print):
        ft.set_gender("Unknown", "male")
        mock_print.assert_called_with("Unknown not found.")

    # --- Interactive Mode: unknown command ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    @patch.object(ft, "save_tree")
    @patch.object(ft, "load_tree", return_value={})
    def test_interactive_unknown_command(self, mock_load, mock_save, mock_print, mock_session):
        # simulate unknown command then exit
        mock_session.prompt.side_effect = ["foobar", "exit"]
        ft.run_interactive_mode()
        printed_texts = [args[0] for args, _ in mock_print.call_args_list]
        self.assertTrue(any("Unknown command" in text for text in printed_texts))

    # --- Interactive Mode: empty command ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    @patch.object(ft, "save_tree")
    @patch.object(ft, "load_tree", return_value={})
    def test_interactive_empty_command(self, mock_load, mock_save, mock_print, mock_session):
        # simulate empty input then exit
        mock_session.prompt.side_effect = ["", "exit"]
        ft.run_interactive_mode()
        # No crash, should still save on exit
        mock_save.assert_called()


if __name__ == "__main__":
    unittest.main()
