# test_family_tree_interactive.py
import unittest
from unittest.mock import patch
import main as ft


class TestFamilyTreeInteractive(unittest.TestCase):
    def setUp(self):
        ft.family_tree.clear()

    # --- Guided Mode ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    @patch.object(ft, "save_tree")
    @patch.object(ft, "print_tree")
    def test_run_guided_mode(self, mock_print_tree, mock_save_tree, mock_print, mock_session):
        mock_session.prompt.side_effect = [
                "Root", "m", "n",  # root ancestor: name, gender, spouse? no
                "",  # guided_add_children ends immediately
                ]
        ft.run_guided_mode()
        self.assertIn("Root", ft.family_tree)
        self.assertEqual(ft.family_tree["Root"]["gender"], "male")
        self.assertIsNone(ft.family_tree["Root"]["spouse"])
        mock_save_tree.assert_called()
        mock_print_tree.assert_called()

    # --- Interactive Mode ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    @patch.object(ft, "save_tree")
    @patch.object(ft, "load_tree", return_value={})
    def test_run_interactive_mode_commands(self, mock_load, mock_save_tree, mock_print, mock_session):
        mock_session.prompt.side_effect = [
                "add Alice",
                "gender Alice female",
                "show",
                "save",
                "exit",
                ]
        ft.run_interactive_mode()
        self.assertIn("Alice", ft.family_tree)
        self.assertEqual(ft.family_tree["Alice"]["gender"], "female")
        self.assertGreaterEqual(mock_save_tree.call_count, 2)
        self.assertTrue(mock_print.called)

    @patch.object(ft, "session")
    @patch("builtins.print")
    @patch.object(ft, "save_tree")
    @patch.object(ft, "load_tree", return_value={})
    def test_run_interactive_mode_unknown_command(self, mock_load, mock_save_tree, mock_print, mock_session):
        mock_session.prompt.side_effect = ["foobar", "exit"]
        ft.run_interactive_mode()
        printed_texts = [args[0] for args, _ in mock_print.call_args_list]
        self.assertTrue(any("Unknown command" in str(text) for text in printed_texts))

    # --- Interactive Mode: spouse command ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    @patch.object(ft, "save_tree")
    @patch.object(ft, "load_tree", return_value={})
    def test_interactive_spouse_command(self, mock_load, mock_save_tree, mock_print, mock_session):
        # pre-populated tree
        mock_load.return_value = {
                "Alice": {"children": [], "spouse": None, "gender": "female"},
                "Bob": {"children": [], "spouse": None, "gender": "male"}
                }
        mock_session.prompt.side_effect = [
                "spouse Alice Bob",
                "exit",
                ]
        ft.run_interactive_mode()
        self.assertEqual(ft.family_tree["Alice"]["spouse"], "Bob")
        self.assertEqual(ft.family_tree["Bob"]["spouse"], "Alice")

    # --- Interactive Mode: child command ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    @patch.object(ft, "save_tree")
    @patch.object(ft, "load_tree", return_value={})
    def test_interactive_child_command(self, mock_load, mock_save_tree, mock_print, mock_session):
        mock_load.return_value = {
                "Parent": {"children": [], "spouse": None, "gender": "male"},
                "Child": {"children": [], "spouse": None, "gender": "female"}
                }
        mock_session.prompt.side_effect = [
                "child Parent Child",
                "exit",
                ]
        ft.run_interactive_mode()
        self.assertIn("Child", ft.family_tree["Parent"]["children"])

    # --- Interactive Mode: help command ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    @patch.object(ft, "save_tree")
    @patch.object(ft, "load_tree", return_value={})
    def test_interactive_help_command(self, mock_load, mock_save_tree, mock_print, mock_session):
        mock_session.prompt.side_effect = [
                "help",
                "exit",
                ]
        ft.run_interactive_mode()
        printed_texts = [args[0] for args, _ in mock_print.call_args_list]
        self.assertTrue(any("Command usage:" in str(text) for text in printed_texts))

        # --- Multi-branch & Multi-layer tree, show tree ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    @patch.object(ft, "save_tree")
    @patch.object(ft, "load_tree")
    def test_interactive_multi_branch_tree(self, mock_load, mock_save_tree, mock_print, mock_session):
        # Pre-populate a multi-branch, multi-layer tree
        mock_load.return_value = {
            "Grandpa": {"children": ["Parent1", "Parent2"], "spouse": "Grandma", "gender": "male"},
            "Grandma": {"children": ["Parent1", "Parent2"], "spouse": "Grandpa", "gender": "female"},
            "Parent1": {"children": ["Child1", "Child2"], "spouse": None, "gender": "male"},
            "Parent2": {"children": [], "spouse": "Parent2Spouse", "gender": "female"},
            "Parent2Spouse": {"children": [], "spouse": "Parent2", "gender": "male"},
            "Child1": {"children": [], "spouse": None, "gender": "female"},
            "Child2": {"children": [], "spouse": None, "gender": "male"}
        }

        mock_session.prompt.side_effect = [
            "show",  # display tree
            "exit"
        ]

        ft.run_interactive_mode()

        # Check that print was called (tree displayed)
        self.assertTrue(mock_print.called)

        # Optionally check that some key labels are in the printed output
        printed_texts = [args[0] for args, _ in mock_print.call_args_list]
        all_printed = "\n".join(str(t) for t in printed_texts)
        self.assertTrue("Grandpa" in all_printed)
        self.assertTrue("Child1" in all_printed)
        self.assertTrue(
            any("Parent2" in text and "Parent2Spouse" in text for text in printed_texts)
        )


    # --- Recursive add children (guided mode) ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    @patch.object(ft, "save_tree")
    @patch.object(ft, "print_tree")
    def test_guided_recursive_add_children(self, mock_print_tree, mock_save_tree, mock_print, mock_session):
        # Simulate a recursive guided input sequence:
        # Root → ChildA → ChildA1 → (finish)
        mock_session.prompt.side_effect = [
            "Root", "m", "n",          # Root
            "ChildA", "f", "n",        # ChildA
            "ChildA1", "m", "n",       # ChildA1
            "",                         # finish ChildA1 children
            "",                         # finish ChildA children
            "",
        ]

        ft.run_guided_mode()

        # Check that tree has recursive structure
        self.assertIn("Root", ft.family_tree)
        self.assertIn("ChildA", ft.family_tree["Root"]["children"])
        self.assertIn("ChildA1", ft.family_tree["ChildA"]["children"])
        self.assertEqual(ft.family_tree["ChildA"]["gender"], "female")
        self.assertEqual(ft.family_tree["ChildA1"]["gender"], "male")

        # Ensure save_tree and print_tree were called
        mock_save_tree.assert_called()
        mock_print_tree.assert_called()



if __name__ == "__main__":
    unittest.main()
