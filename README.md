# obsidian-archive-skill

Privacy-safe Obsidian vault workflows for Codex.

This repository packages a reusable Codex skill for working with Obsidian vaults through metadata, properties, `abstract` callouts, paths, and Obsidian-native search queries while avoiding full-note body access by default.

## What It Does

- inspects vault structure with the official `obsidian` CLI when available
- summarizes Markdown notes using frontmatter and `abstract` callouts only
- edits frontmatter properties safely
- creates materialized search notes under a vault's top-level `search/` directory
- supports archive and research workflows without using generated search notes as source material

## Privacy Boundary

This skill is intentionally metadata-first.

- It reads frontmatter properties, note paths, titles, tags, and `abstract` callouts.
- It does not read full note bodies as part of the normal workflow.
- It does not pass full note text to other agents or providers.
- It expects generated search outputs to include citations and a full source list.

## Repository Layout

```text
.
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── obsidian-cli.md
│   ├── obsidian-notes.md
│   └── obsidian-search.md
└── scripts/
    └── obsidian_note_tools.py
```

## Main Components

`SKILL.md`

Core skill instructions, workflow rules, privacy rules, and usage guidance.

`scripts/obsidian_note_tools.py`

Helper script for:

- `summarize`
- `set-property`
- `materialize-search`

`references/`

Focused reference docs for the official Obsidian CLI, note structure, and Obsidian Search syntax.

## Requirements

- Python 3
- Obsidian desktop app if your local `obsidian` CLI depends on it
- Optional: `PyYAML` for richer YAML handling

The helper script works without `PyYAML` by falling back to a lightweight YAML reader/writer.

## Quick Start

Run the helper directly from the repo:

```bash
python3 scripts/obsidian_note_tools.py --help
```

Summarize vault metadata without reading full note bodies:

```bash
python3 scripts/obsidian_note_tools.py summarize /path/to/vault --format json
```

Only return notes with `abstract` callouts:

```bash
python3 scripts/obsidian_note_tools.py summarize /path/to/vault --has-abstract
```

Set or remove a frontmatter property:

```bash
python3 scripts/obsidian_note_tools.py set-property /path/to/note.md status --value Archived
python3 scripts/obsidian_note_tools.py set-property /path/to/note.md obsolete --remove
```

Create a combined live-plus-cited search note:

```bash
python3 scripts/obsidian_note_tools.py materialize-search \
  /path/to/vault/search/archive-review.md \
  --mode both \
  --title "Archive review" \
  --query 'tag:#archive OR [status:Archived]' \
  --results-json /path/to/results.json \
  --overwrite
```

## Using The Skill In Codex

Copy this folder into your Codex skills directory, or keep it in a repo and install it through your preferred skill workflow.

The skill entry point is:

- [SKILL.md](./SKILL.md)

UI metadata lives in:

- [agents/openai.yaml](./agents/openai.yaml)

## Notes On Reuse

- Paths inside the skill package are relative so the repo is portable.
- The workflow assumes generated artifacts belong inside the target vault's top-level `search/` directory.
- Existing notes inside `search/` should not be reused as evidence for new retrieval tasks.

## License

Add the license that matches how you want others to reuse the skill.
