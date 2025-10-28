# Model Working Guide

- Commit messages: Use real newlines in the body. Do not encode line breaks as literal "\n" characters. Write multi-line commit bodies exactly as they should appear when viewed via `git log`.
- Scope: This rule applies to all commits in this repository.
- Rationale: Ensures readable history and proper formatting in Git tools.
This repository expects any coding/model agent to consult two authority files on this machine before writing code or creating commits. These files live outside the repo and are referenced by absolute path.

Required rule files (absolute paths)
- /Users/hananiah/Developer/Commit_Message_Rules.md
- /Users/hananiah/Developer/Codegen_Clean_Code_Rules.md

Agent requirements
- Always read both files in full before starting any task in this repo.
- Summarize the rules relevant to the current change and keep them visible while working.
- Apply the code-generation and cleanliness guidance from Codegen_Clean_Code_Rules.md to all code and docs.
- Format commit messages per Commit_Message_Rules.md. Use real newlines in commit bodies; never encode line breaks as literal "\n".

When access fails
- If either path is not accessible from the current environment, pause and request the content or a pasted copy from the user. Do not infer or guess rules.
- Proceed only after confirming you have the latest content of both files, or explicit confirmation from the user to continue without them for the current change.

Conflict resolution
- If these rules conflict with repository-local guidance, prefer the most specific and most recent instruction related to the changed files. When unsure, ask for clarification.

Scope
- These instructions apply to all changes in this repository, including code, tests, documentation, and commit messages.


## Repository-local Commit Rules

These commit-related rules are mandatory for any coding/model agent working in this repo:

- Always run the full test suite before committing any change.
  - Command: `python -m unittest -q`.
  - Do not commit if tests fail; fix or revert first.

- Always request explicit user permission before running any `git commit` command.
  - Ask for approval for any action that writes to VCS metadata.

- Stage intentionally, commit surgically.
  - Clear the index before staging when in doubt: `git reset`.
  - Stage only intended files explicitly with `git add <paths>`.

- Commit message formatting and content are governed by the external Rule files and must be followed.
