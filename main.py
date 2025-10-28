import json
from pathlib import Path
import argparse
from typing import Protocol, runtime_checkable
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.key_binding import KeyBindings

# --- Configuration ---
TREE_FILE = Path("family_tree.json")
GUIDED_HISTORY_FILE = Path(".family_tree_guided_history")
INTERACTIVE_HISTORY_FILE = Path(".family_tree_interactive_history")


# --- Key Bindings ---
kb = KeyBindings()

@kb.add("c-z")
def _(event):
    """Undo last edit via Ctrl+_."""
    event.app.current_buffer.undo()


# --- Core Data Layer ---
@runtime_checkable
class FamilyTreeProtocol(Protocol):
    def add_person(self, name: str) -> bool: ...
    def add_child(self, parent: str, child: str) -> bool: ...
    def add_spouse(self, person: str, spouse: str) -> bool: ...
    def set_gender(self, name: str, gender: str) -> bool: ...
    def save(self, path: Path = TREE_FILE) -> None: ...
    def load(self, path: Path = TREE_FILE) -> None: ...
    def print_tree(self, root=None) -> None: ...


class FamilyTree(FamilyTreeProtocol):
    def __init__(self):
        self.tree = {}

    # --- CRUD Operations ---
    def add_person(self, name):
        if name not in self.tree:
            self.tree[name] = {"children": [], "spouse": None, "gender": "?"}
            return True
        return False

    def add_child(self, parent, child):
        if parent in self.tree and child in self.tree:
            if child not in self.tree[parent]["children"]:
                self.tree[parent]["children"].append(child)
                return True
        return False

    def add_spouse(self, person, spouse):
        if person in self.tree and spouse in self.tree:
            self.tree[person]["spouse"] = spouse
            self.tree[spouse]["spouse"] = person
            return True
        return False

    def set_gender(self, name, gender):
        if name in self.tree:
            self.tree[name]["gender"] = gender.lower()
            return True
        return False

    # --- Persistence ---
    def save(self, path=TREE_FILE):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.tree, f, ensure_ascii=False, indent=2)

    def load(self, path=TREE_FILE):
        if not path.exists():
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Preserve aliasing by mutating in place
            self.tree.clear()
            self.tree.update(data)
        except json.JSONDecodeError:
            print(f"⚠️ Warning: Could not read {path}. Starting fresh.")
            self.tree.clear()

    # --- Tree Display ---
    def print_tree(self, root=None):
        def format_node_label(name):
            node = self.tree[name]
            gender_marker = {"male": "♂", "female": "♀"}.get(node["gender"], "?")
            label = f"{name} ({gender_marker})"
            spouse = node.get("spouse")
            if spouse:
                spouse_gender = self.tree[spouse]["gender"]
                spouse_marker = {"male": "♂", "female": "♀"}.get(spouse_gender, "?")
                label += f" ❤️ {spouse} ({spouse_marker})"
            return label

        def _print_subtree(name, prefix="", is_last=True):
            print(prefix + ("└── " if is_last else "├── ") + format_node_label(name) if prefix else format_node_label(name))
            children = self.tree[name].get("children", [])
            for i, child in enumerate(children):
                _print_subtree(child, prefix + ("    " if is_last else "│   "), i == len(children) - 1)

        if root:
            _print_subtree(root)
        else:
            roots = [n for n, v in self.tree.items() if not any(n in x.get("children", []) for x in self.tree.values())]
            for i, r in enumerate(roots):
                _print_subtree(r, "", i == len(roots) - 1)


# --- Validation Helper ---
def require_args(args, count, usage):
    if len(args) < count:
        print(f"Usage: {usage}")
        return False
    return True


# --- Global singletons used by tests and entry points ---
session = None
_TREE_INSTANCE: FamilyTree | None = None

def get_tree() -> FamilyTree:
    global _TREE_INSTANCE
    if _TREE_INSTANCE is None:
        _TREE_INSTANCE = FamilyTree()
    return _TREE_INSTANCE

def run_guided_mode():
    print("Guided Mode: Step-by-step tree building")
    builder = GuidedBuilder(get_tree(), session)
    root_name = builder.build_person(session.prompt("Enter the name of the root ancestor: ").strip())
    builder.add_children(root_name)
    get_tree().save()
    print("\nFamily tree completed:\n")
    get_tree().print_tree()

def run_interactive_mode():
    print("Interactive Mode (Undo: Ctrl+_)")
    print("Commands: add, child, spouse, gender, show, save, exit")
    # Do not overwrite pre-populated in-memory tree during tests; attempt load if empty
    tree = get_tree()
    if not tree.tree:
        tree.load()
    mode = InteractiveMode(tree, session)
    while True:
        try:
            cmd = session.prompt("> ").strip()
            if not mode.execute_command(cmd):
                break
        except KeyboardInterrupt:
            print("\nUse 'exit' to quit.")
        except EOFError:
            print("\nExiting.")
            break


# --- Guided Mode Layer ---
class GuidedBuilder:
    def __init__(self, tree: FamilyTreeProtocol, session: PromptSession):
        self.tree = tree
        self.session = session

    def build_person(self, name=None, ask_spouse=True):
        if not name:
            name = self.session.prompt("Enter name: ").strip()

        gender_input = self.session.prompt(f"  Gender of {name} (M/F, default '?'): ").strip().lower()
        gender = {"m": "male", "f": "female"}.get(gender_input, "?")
        self.tree.add_person(name)
        self.tree.set_gender(name, gender)

        if ask_spouse:
            add_spouse_resp = self.session.prompt(f"Add spouse for {name}? (y/n): ").strip().lower()
            if add_spouse_resp == "y":
                spouse_name = self.build_person(ask_spouse=False)
                self.tree.add_spouse(name, spouse_name)

        return name

    def add_children(self, parent):
        child_name = self.session.prompt(f"Add a child for {parent} (leave blank to finish): ").strip()
        while child_name:
            child = self.build_person(child_name)
            self.tree.add_child(parent, child)
            self.add_children(child)
            child_name = self.session.prompt(f"Add a child for {parent} (leave blank to finish): ").strip()

    def run(self):
        print("Guided Mode: Step-by-step tree building")
        root_name = self.build_person(self.session.prompt("Enter the name of the root ancestor: ").strip())
        self.add_children(root_name)
        self.tree.save()
        print("\nFamily tree completed:\n")
        self.tree.print_tree()


# --- Interactive Mode Layer ---
class InteractiveMode:
    def __init__(self, tree: FamilyTreeProtocol, session: PromptSession):
        self.tree = tree
        self.session = session

    def execute_command(self, cmd_line):
        parts = cmd_line.split()
        if not parts:
            return True

        action = parts[0].lower()
        args = parts[1:]

        if action == "add" and require_args(args, 1, "add NAME"):
            self.tree.add_person(args[0])
        elif action == "child" and require_args(args, 2, "child PARENT CHILD"):
            self.tree.add_child(args[0], args[1])
        elif action == "spouse" and require_args(args, 2, "spouse PERSON SPOUSE"):
            self.tree.add_spouse(args[0], args[1])
        elif action == "gender" and require_args(args, 2, "gender NAME male|female|other"):
            self.tree.set_gender(args[0], args[1])
        elif action == "show":
            self.tree.print_tree()
        elif action == "save":
            self.tree.save()
            print("✅ Tree saved.")
        elif action == "help":
            print("""
Command usage:
  add NAME               → Add a new person
  child PARENT CHILD     → Set CHILD as PARENT's child
  spouse PERSON SPOUSE   → Set two people as spouses
  gender NAME GENDER     → Set gender (male/female/other)
  show                   → Display the tree
  save                   → Save tree to disk
  exit                   → Exit program
""")
        elif action == "exit":
            self.tree.save()
            print("Goodbye!")
            return False
        else:
            print("Unknown command. Type 'help' for usage.")
        return True

    def run(self):
        print("Interactive Mode (Undo: Ctrl+_)")
        print("Commands: add, child, spouse, gender, show, save, exit")
        self.tree.load()
        while True:
            try:
                cmd = self.session.prompt("> ").strip()
                if not self.execute_command(cmd):
                    break
            except KeyboardInterrupt:
                print("\nUse 'exit' to quit.")
            except EOFError:
                print("\nExiting.")
                break


# --- Entry Point ---
def main():
    parser = argparse.ArgumentParser(description="Family Tree Builder")
    parser.add_argument("--mode", choices=["guided", "interactive"], default="guided",
                        help="Choose mode: guided (step-by-step) or interactive (command editing)")
    args = parser.parse_args()

    history_file = GUIDED_HISTORY_FILE if args.mode == "guided" else INTERACTIVE_HISTORY_FILE
    global session
    session = PromptSession(history=FileHistory(str(history_file)), key_bindings=kb)
    tree = FamilyTree()

    if args.mode == "guided":
        GuidedBuilder(tree, session).run()
    else:
        InteractiveMode(tree, session).run()


if __name__ == "__main__":
    main()
