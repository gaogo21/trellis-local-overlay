# Trellis Local Overlay

This overlay installs the local Trellis customizations used by `zgzl_drone_frontend` into another Trellis-initialized repository.

## What It Installs

- Dual-agent review gate in `.trellis/workflow.md`.
- `trellis-check` Step 0 requiring `review-comm.md` before `check.jsonl`.
- `trellis-dual-agent-review` project-local skill.
- `comm.py read` compatibility for Markdown heading message blocks.
- Regression tests for `comm.py`.
- Frontend quality preferences:
  - read-only-first analysis
  - numbered answers for multi-part questions
  - evidence-backed conclusions
  - dual-agent communication through `review-comm.md`
  - direct user authorization required for acceptance relaxation

## Install Into Another Repository

Run `trellis init` in the target repository first. Then install this overlay:

```bash
/Users/zyy/Documents/01GitHub/trellis-local-overlay/install.sh /absolute/path/to/target-repo
```

Verify the installation:

```bash
/Users/zyy/Documents/01GitHub/trellis-local-overlay/verify.sh /absolute/path/to/target-repo
```

If you are already inside the target repository, the path argument can be omitted:

```bash
/Users/zyy/Documents/01GitHub/trellis-local-overlay/install.sh
/Users/zyy/Documents/01GitHub/trellis-local-overlay/verify.sh
```

## Safety Notes

- The installer only copies files under `files/`.
- Existing target files are backed up to `.trellis-overlay-backups/<timestamp>/`.
- The overlay does not copy `.trellis/tasks/`, `.trellis/workspace/`, `.trellis/.runtime/`, `.trellis/.developer`, or current repository business code.

## After Installing

In dual-agent tasks, Agent-Test should:

```bash
python3 ./.trellis/scripts/task.py current --source
python3 ./.trellis/scripts/comm.py status --task <task>
python3 ./.trellis/scripts/comm.py read --task <task> --filter Agent-Dev
```

Then Agent-Test runs verification and writes the result back to `review-comm.md`.
