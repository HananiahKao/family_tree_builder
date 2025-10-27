# test_family_tree_error_handling.py
import unittest
from unittest.mock import patch
import main as ft


class TestFamilyTreeErrorHandling(unittest.TestCase):
    def setUp(self):
        if hasattr(ft, "_TREE_INSTANCE"):
            ft._TREE_INSTANCE = ft.FamilyTree()

    # --- Operations: missing arguments ---
    @patch("builtins.print")
    def test_add_person_no_name(self, mock_print):
        # simulate via InteractiveMode to validate messages
        mode = ft.InteractiveMode(ft.get_tree(), None)
        mode.execute_command("")
        ft.get_tree().add_person("")  # no effect, but shouldn't print
        mock_print.assert_not_called()

    @patch("builtins.print")
    def test_add_child_missing_args(self, mock_print):
        mode = ft.InteractiveMode(ft.get_tree(), None)
        with patch.object(ft, 'require_args', return_value=False):
            mode.execute_command("child  ")

    @patch("builtins.print")
    def test_add_child_nonexistent_people(self, mock_print):
        t = ft.get_tree()
        t.add_person("Parent")
        t.add_child("Parent", "NonExistentChild")
        # no printed error from core logic; ensure not called
        mock_print.assert_not_called()

    @patch("builtins.print")
    def test_add_spouse_missing_args(self, mock_print):
        mode = ft.InteractiveMode(ft.get_tree(), None)
        with patch.object(ft, 'require_args', return_value=False):
            mode.execute_command("spouse  ")

    @patch("builtins.print")
    def test_add_spouse_nonexistent_people(self, mock_print):
        t = ft.get_tree()
        t.add_person("Alice")
        t.add_spouse("Alice", "Bob")
        mock_print.assert_not_called()

    @patch("builtins.print")
    def test_set_gender_missing_args(self, mock_print):
        mode = ft.InteractiveMode(ft.get_tree(), None)
        with patch.object(ft, 'require_args', return_value=False):
            mode.execute_command("gender  ")

    @patch("builtins.print")
    def test_set_gender_nonexistent_person(self, mock_print):
        t = ft.get_tree()
        t.set_gender("Unknown", "male")
        mock_print.assert_not_called()

    # --- Interactive Mode: unknown command ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    def test_interactive_unknown_command(self, mock_print, mock_session):
        # simulate unknown command then exit
        mock_session.prompt.side_effect = ["foobar", "exit"]
        ft.run_interactive_mode()
        printed_texts = [args[0] for args, _ in mock_print.call_args_list]
        self.assertTrue(any("Unknown command" in text for text in printed_texts))

    # --- Interactive Mode: empty command ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    def test_interactive_empty_command(self, mock_print, mock_session):
        # simulate empty input then exit
        mock_session.prompt.side_effect = ["", "exit"]
        ft.run_interactive_mode()
        # No crash; interactive prints headers only
        self.assertTrue(mock_print.called)


if __name__ == "__main__":
    unittest.main()
