# test_family_tree_interactive.py
import unittest
from unittest.mock import patch
import main as ft


class TestFamilyTreeInteractive(unittest.TestCase):
    def setUp(self):
        if hasattr(ft, "_TREE_INSTANCE"):
            ft._TREE_INSTANCE = ft.FamilyTree()

    # --- Guided Mode ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    def test_run_guided_mode(self, mock_print, mock_session):
        mock_session.prompt.side_effect = [
                "Root", "m", "n",  # root ancestor: name, gender, spouse? no
                "",  # guided_add_children ends immediately
                ]
        ft.run_guided_mode()
        t = ft.get_tree().tree
        self.assertIn("Root", t)
        self.assertEqual(t["Root"]["gender"], "male")
        self.assertIsNone(t["Root"]["spouse"])
        self.assertTrue(mock_print.called)

    # --- Interactive Mode ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    def test_run_interactive_mode_commands(self, mock_print, mock_session):
        mock_session.prompt.side_effect = [
                "add Alice",
                "gender Alice female",
                "show",
                "save",
                "exit",
                ]
        ft.run_interactive_mode()
        t = ft.get_tree().tree
        self.assertIn("Alice", t)
        self.assertEqual(t["Alice"]["gender"], "female")
        self.assertTrue(mock_print.called)

    @patch.object(ft, "session")
    @patch("builtins.print")
    def test_run_interactive_mode_unknown_command(self, mock_print, mock_session):
        mock_session.prompt.side_effect = ["foobar", "exit"]
        ft.run_interactive_mode()
        printed_texts = [args[0] for args, _ in mock_print.call_args_list]
        self.assertTrue(any("Unknown command" in str(text) for text in printed_texts))

    # --- Interactive Mode: spouse command ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    def test_interactive_spouse_command(self, mock_print, mock_session):
        # pre-populated via tree instance
        t = ft.get_tree()
        t.add_person("Alice")
        t.add_person("Bob")
        mock_session.prompt.side_effect = [
                "spouse Alice Bob",
                "exit",
                ]
        ft.run_interactive_mode()
        self.assertEqual(t.tree["Alice"]["spouse"], "Bob")
        self.assertEqual(t.tree["Bob"]["spouse"], "Alice")

    # --- Interactive Mode: child command ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    def test_interactive_child_command(self, mock_print, mock_session):
        t = ft.get_tree()
        t.add_person("Parent")
        t.add_person("Child")
        mock_session.prompt.side_effect = [
                "child Parent Child",
                "exit",
                ]
        ft.run_interactive_mode()
        self.assertIn("Child", t.tree["Parent"]["children"])

    # --- Interactive Mode: help command ---
    @patch.object(ft, "session")
    @patch("builtins.print")
    def test_interactive_help_command(self, mock_print, mock_session):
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
    def test_interactive_multi_branch_tree(self, mock_print, mock_session):
        # Pre-populate a multi-branch, multi-layer tree
        t = ft.get_tree()
        t.add_person("Grandpa"); t.set_gender("Grandpa", "male")
        t.add_person("Grandma"); t.set_gender("Grandma", "female")
        t.add_spouse("Grandpa", "Grandma")
        t.add_person("Parent1"); t.set_gender("Parent1", "male")
        t.add_person("Parent2"); t.set_gender("Parent2", "female")
        t.add_child("Grandpa", "Parent1"); t.add_child("Grandpa", "Parent2")
        t.add_person("Parent2Spouse"); t.set_gender("Parent2Spouse", "male")
        t.add_spouse("Parent2", "Parent2Spouse")
        t.add_person("Child1"); t.set_gender("Child1", "female")
        t.add_person("Child2"); t.set_gender("Child2", "male")
        t.add_child("Parent1", "Child1"); t.add_child("Parent1", "Child2")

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
    def test_guided_recursive_add_children(self, mock_print, mock_session):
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
        t = ft.get_tree().tree
        self.assertIn("Root", t)
        self.assertIn("ChildA", t["Root"]["children"])
        self.assertIn("ChildA1", t["ChildA"]["children"])
        self.assertEqual(t["ChildA"]["gender"], "female")
        self.assertEqual(t["ChildA1"]["gender"], "male")

        # Ensure printing occurred
        self.assertTrue(mock_print.called)



if __name__ == "__main__":
    unittest.main()
