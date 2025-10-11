import json
from pathlib import Path
import argparse
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.key_binding import KeyBindings

# --- Configuration ---
TREE_FILE = Path("family_tree.json")
GUIDED_HISTORY_FILE = Path(".family_tree_guided_history")
INTERACTIVE_HISTORY_FILE = Path(".family_tree_interactive_history")

# --- Core Data ---
family_tree = {}

# --- Global Session ---
session = None  # Will be initialized later after mode selection

# --- Key Bindings ---
kb = KeyBindings()

@kb.add("c-z")
def _(event):
    """Undo last edit via Ctrl+_."""
    event.app.current_buffer.undo()

# --- Save/Load ---
def save_tree():
    with open(TREE_FILE, "w", encoding="utf-8") as f:
        json.dump(family_tree, f, ensure_ascii=False, indent=2)

def load_tree():
    if TREE_FILE.exists():
        with open(TREE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

# --- Operations ---
def add_person(name):
    if not name:
        print("Usage: add NAME")
        return
    if name not in family_tree:
        family_tree[name] = {"children": [], "spouse": None, "gender": "?"}
    else:
        print(f"{name} already exists.")

def add_child(parent, child):
    if not parent or not child:
        print("Usage: child PARENT CHILD")
        return
    if parent in family_tree and child in family_tree:
        if child not in family_tree[parent]["children"]:
            family_tree[parent]["children"].append(child)
    else:
        print("Parent or child not found.")

def add_spouse(person, spouse):
    if not person or not spouse:
        print("Usage: spouse PERSON SPOUSE")
        return
    if person in family_tree and spouse in family_tree:
        family_tree[person]["spouse"] = spouse
        family_tree[spouse]["spouse"] = person
    else:
        print("Both people must exist to set them as spouses.")

def set_gender(name, gender):
    if not name or not gender:
        print("Usage: gender NAME male|female|other")
        return
    if name in family_tree:
        family_tree[name]["gender"] = gender.lower()
    else:
        print(f"{name} not found.")

# --- Display ---
def print_tree(root=None):
    """
    Print the family tree in a true tree command style.
    Root level has no dot.
    Shows gender markers and spouses.
    """

    def _print_subtree(node_name, prefix="", is_last=True):
        node = family_tree[node_name]
        # Node label with gender
        gender_marker = {"male": "♂", "female": "♀"}.get(node["gender"], "?")
        label = f"{node_name} ({gender_marker})"

        # Add spouse if exists
        if node.get("spouse"):
            spouse = node["spouse"]
            spouse_gender = family_tree[spouse]["gender"]
            spouse_marker = {"male": "♂", "female": "♀"}.get(spouse_gender, "?")
            label += f" ❤️ {spouse} ({spouse_marker})"

        # Connector for non-root nodes
        connector = ""
        if prefix:
            connector = "└── " if is_last else "├── "
        print(prefix + connector + label)

        # Prepare prefix for children
        children = node.get("children", [])
        for i, child in enumerate(children):
            is_last_child = (i == len(children) - 1)
            new_prefix = prefix + ("    " if is_last else "│   ")
            _print_subtree(child, new_prefix, is_last_child)

    # Determine roots if root not given
    if root is None:
        roots = [n for n, v in family_tree.items() if not any(n in x.get("children", []) for x in family_tree.values())]
        for i, r in enumerate(roots):
            is_last_root = (i == len(roots) - 1)
            _print_subtree(r, "", is_last_root)
    else:
        _print_subtree(root, "", True)

# --- Guided Mode ---
def guided_build_person(name=None):
    if not name:
        name = session.prompt("Enter name: ").strip()
    gender = session.prompt(f"  Gender of {name} (M/F/Other, default '?'): ").strip().lower()
    if not gender:
        gender = "?"
    person = {"children": [], "spouse": None, "gender": gender}
    family_tree[name] = person

    # Spouse
    add_spouse_resp = session.prompt(f"Add spouse for {name}? (y/n): ").strip().lower()
    if add_spouse_resp == "y":
        spouse_name = session.prompt(f"  Spouse name for {name}: ").strip()
        spouse_gender = session.prompt(f"  Gender of {spouse_name} (M/F/Other, default '?'): ").strip().lower()
        if not spouse_gender:
            spouse_gender = "?"
        family_tree[spouse_name] = {"children": [], "spouse": None, "gender": spouse_gender}
        add_spouse_pair(name, spouse_name)

    return name

def add_spouse_pair(person, spouse):
    family_tree[person]["spouse"] = spouse
    family_tree[spouse]["spouse"] = person

def guided_add_children(parent):
    while True:
        child_name = session.prompt(f"Add a child for {parent} (leave blank to finish): ").strip()
        if not child_name:
            break
        child = guided_build_person(child_name)
        family_tree[parent]["children"].append(child)
        guided_add_children(child)

def run_guided_mode():
    print("Guided Mode: Step-by-step tree building")
    root_name = guided_build_person(session.prompt("Enter the name of the root ancestor: ").strip())
    guided_add_children(root_name)
    save_tree()
    print("\nFamily tree completed:\n")
    print_tree()

# --- Interactive Mode ---
def run_interactive_mode():
    print("Interactive Mode (Undo: Ctrl+_)")
    print("Commands: add, child, spouse, gender, show, save, exit")
    print("Type 'help' for command usage.\n")

    global family_tree
    family_tree = load_tree()

    while True:
        try:
            cmd = session.prompt("> ").strip()
            if not cmd:
                continue

            parts = cmd.split()
            action = parts[0].lower()

            if action == "add":
                add_person(parts[1] if len(parts) > 1 else "")
            elif action == "child":
                add_child(parts[1] if len(parts) > 1 else "", parts[2] if len(parts) > 2 else "")
            elif action == "spouse":
                add_spouse(parts[1] if len(parts) > 1 else "", parts[2] if len(parts) > 2 else "")
            elif action == "gender":
                set_gender(parts[1] if len(parts) > 1 else "", parts[2] if len(parts) > 2 else "")
            elif action == "show":
                print_tree()
            elif action == "save":
                save_tree()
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
                save_tree()
                print("Goodbye!")
                break
            else:
                print("Unknown command. Type 'help' for usage.")

            save_tree()

        except KeyboardInterrupt:
            print("\nUse 'exit' to quit.")
        except EOFError:
            print("\nExiting.")
            break

# --- Entry Point ---
def main():
    global session

    parser = argparse.ArgumentParser(description="Family Tree Builder")
    parser.add_argument("--mode", choices=["guided", "interactive"], default="guided",
                        help="Choose mode: guided (step-by-step) or interactive (command editing)")
    args = parser.parse_args()

    # Initialize session based on mode with correct history file
    history_file = GUIDED_HISTORY_FILE if args.mode == "guided" else INTERACTIVE_HISTORY_FILE
    print(history_file)
    session = PromptSession(history=FileHistory(str(history_file)), key_bindings=kb)

    # Run the selected mode
    if args.mode == "guided":
        run_guided_mode()
    else:
        run_interactive_mode()

if __name__ == "__main__":
    main()
