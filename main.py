import json
from pathlib import Path
import argparse
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.key_binding import KeyBindings

# --- Configuration ---
TREE_FILE = Path("family_tree.json")
HISTORY_FILE = Path(".family_tree_history")

# --- Core Data ---
family_tree = {}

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
def print_tree(root=None, indent=0):
    if root is None:
        roots = [n for n, v in family_tree.items() if not any(n in x["children"] for x in family_tree.values())]
        for r in roots:
            print_tree(r)
        return

    node = family_tree[root]
    gender_marker = {"male": "♂", "female": "♀"}.get(node["gender"], "?")
    spouse = f" ❤️ {node['spouse']}" if node["spouse"] else ""
    print("  " * indent + f"- {root} ({gender_marker}){spouse}")

    for child in node["children"]:
        print_tree(child, indent + 1)

# --- Guided Mode ---
def guided_build_person(name=None):
    if not name:
        name = input("Enter name: ").strip()
    gender = input(f"  Gender of {name} (M/F/Other, default '?'): ").strip().lower()
    if not gender:
        gender = "?"
    person = {"children": [], "spouse": None, "gender": gender}
    family_tree[name] = person

    # Spouse
    add_spouse_resp = input(f"Add spouse for {name}? (y/n): ").strip().lower()
    if add_spouse_resp == "y":
        spouse_name = input(f"  Spouse name for {name}: ").strip()
        spouse_gender = input(f"  Gender of {spouse_name} (M/F/Other, default '?'): ").strip().lower()
        if not spouse_gender:
            spouse_gender = "?"
        spouse_person = {"children": [], "spouse": None, "gender": spouse_gender}
        family_tree[spouse_name] = spouse_person
        add_spouse_pair(name, spouse_name)

    return name

def add_spouse_pair(person, spouse):
    family_tree[person]["spouse"] = spouse
    family_tree[spouse]["spouse"] = person

def guided_add_children(parent):
    while True:
        child_name = input(f"Add a child for {parent} (leave blank to finish): ").strip()
        if not child_name:
            break
        child = guided_build_person(child_name)
        family_tree[parent]["children"].append(child)
        guided_add_children(child)

def run_guided_mode():
    print("Guided Mode: Step-by-step tree building")
    root_name = guided_build_person(input("Enter the name of the root ancestor: ").strip())
    guided_add_children(root_name)
    save_tree()
    print("\nFamily tree completed:\n")
    print_tree()

# --- Interactive Mode ---
def run_interactive_mode():
    kb = KeyBindings()

    @kb.add("c-z")
    def _(event):
        """Undo last edit via Ctrl+_."""
        event.app.current_buffer.undo()

    session = PromptSession(history=FileHistory(str(HISTORY_FILE)), key_bindings=kb)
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
    parser = argparse.ArgumentParser(description="Family Tree Builder")
    parser.add_argument("--mode", choices=["guided", "interactive"], default="guided",
                        help="Choose mode: guided (step-by-step) or interactive (command editing)")
    args = parser.parse_args()

    if args.mode == "guided":
        run_guided_mode()
    else:
        run_interactive_mode()

if __name__ == "__main__":
    main()
