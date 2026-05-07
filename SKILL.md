---
name: obsidian-archive-skill
description: Safely inspect and organize Obsidian vault content for archive and research workflows while minimizing exposure of full note bodies. Use when Codex needs to inspect vault structure, list files, folders, links, tags, tasks, properties, or commands, run safe Obsidian CLI operations, compose Obsidian Search queries, create generated search notes, update Properties, read abstract callouts, or prepare metadata-level context for another agent without sharing full note text.
---

# obsidian-archive-skill

Use this skill to work on Obsidian notes through frontmatter Properties, `abstract` callouts, paths, and search expressions. Do not read or expose the full text body of notes from the vault.

## Quick Start

1. Confirm the vault root.
2. Execute `obsidian` CLI commands outside the sandbox so the launcher can communicate with the desktop application.
3. Confirm that the Obsidian desktop app is running before relying on the official CLI. On some setups the launcher prints an error instead of help when the app is not available.
4. Prefer the official `obsidian` CLI for vault inspection, file listing, folders, links, tags, tasks, Properties, commands, plugins, themes, tabs, and search view interactions. Consult [references/obsidian-cli.md](references/obsidian-cli.md).
5. Immediately locate the vault's own top-level `search/` directory in the filesystem. Create no output outside that directory.
6. Point the helper at the vault root or a vault subfolder only. Do not point it at the whole repository unless the repository itself is the vault.
7. When searching for information, exclude notes that are already inside the vault's top-level `search/` directory. Do not use generated search pages as source material.
8. Use `python3 scripts/obsidian_note_tools.py summarize <vault-or-folder> [additional-targets...]` to collect note paths, frontmatter, and `abstract` callouts from Markdown notes only, without reading or returning full note bodies.
9. The helper accepts one or more vault-scoped targets per invocation. Use this for selected notes, selected folders, or the full vault root, but stay at the metadata level.
10. Assume some vault notes may contain invalid UTF-8. The helper should continue with replacement decoding and surface the issue in metadata instead of failing the scan.
11. When the task needs Obsidian-native search semantics, write or refine a Search query rather than approximating it with plain text grep.
12. When the user wants information from the vault, always generate a materialized search note under the vault's own top-level `search/` directory as the output artifact. Use `python3 scripts/obsidian_note_tools.py materialize-search ...` to create a note with a live Search section and a Citations section.
13. When the task needs frontmatter edits, prefer `obsidian property:set` or `obsidian property:remove` when the app is available, and use `python3 scripts/obsidian_note_tools.py set-property ...` as the file-based fallback.

## Decision Guide

- Need a safe overview of many notes: use `summarize`.
- Need to inspect only the `abstract` callout of one or more notes: use `summarize` and read the `abstract` field from the JSON output.
- Need to update Properties/frontmatter: prefer `obsidian property:set` or `obsidian property:remove`; use `set-property` as fallback.
- Need information from the vault: generate a materialized search page with `materialize-search --mode both` and write it under the vault's own top-level `<vault>/search/`.
- Need vault structure, files, folders, links, backlinks, unresolved links, or orphan/dead-end diagnostics: prefer the official CLI.
- Need tags, aliases, Properties, tasks, commands, plugins, themes, tabs, bookmarks, or vault metadata: prefer the official CLI.
- Need advanced search logic such as property filters, grouping, regex, `OR`, or nested expressions: consult [references/obsidian-search.md](references/obsidian-search.md).
- Need the official command list or exact CLI syntax: consult [references/obsidian-cli.md](references/obsidian-cli.md).
- Need exact syntax for callouts, frontmatter-backed Properties, or query blocks: consult [references/obsidian-notes.md](references/obsidian-notes.md).

## CLI Rules

Prefer the official CLI when it can answer the question without exposing full note bodies.

Safe and encouraged command families include:

- `vault`, `vaults`, `files`, `folders`, `file`, `folder`
- `links`, `backlinks`, `unresolved`, `orphans`, `deadends`
- `tags`, `tag`, `aliases`, `properties`, `property:read`, `property:set`, `property:remove`
- `tasks`, `task`, `commands`, `command`, `hotkeys`, `plugins`, `themes`, `tabs`, `workspace`, `bookmarks`
- `search`, `search:context`, `search:open`
- `create`, `append`, `prepend`, `move`, `rename`, `open`, `bookmark`

Commands that read full note text are outside this skill's privacy boundary and should not be used for vault content retrieval:

- `read`
- `daily:read`
- `history:read`
- `sync:read`
- `template:read`
- `random:read`

Use `vault=<name>` when the user works across multiple vaults or when the active vault is ambiguous.

## Workflow

### Build metadata-level context first

Read only Properties/frontmatter and `abstract` callouts. Treat full note bodies as out of scope for this skill.

Scope every operation to the Obsidian vault. Do not scan unrelated repository files or explain failures in terms of "the whole repo" when the intended target is the vault.
Do not say you are "fetching source notes" or "getting likely notes." The skill must inspect only Properties and `abstract` callouts from the chosen vault target.
Do not treat existing generated search notes as evidence. Exclude notes inside the vault's top-level `search/` directory from information retrieval.

```bash
python3 scripts/obsidian_note_tools.py summarize /path/to/vault --format pretty
python3 scripts/obsidian_note_tools.py summarize /path/to/vault --path-glob '*.md' --has-abstract
python3 scripts/obsidian_note_tools.py summarize /path/to/vault/Projects /path/to/vault/Meetings --format json
python3 scripts/obsidian_note_tools.py summarize /path/to/vault/Projects/Alpha.md /path/to/vault/Projects/Beta.md
```

The summary output includes:

- relative path
- title
- frontmatter properties
- detected `abstract` callout text
- `encoding_errors` flag when invalid UTF-8 had to be repaired during decoding
- lightweight body stats

Do not read the full Markdown file into model context. If the task cannot be completed from Properties and `abstract` callouts, stop and tell the user this skill is intentionally limited to metadata-level handling.

When preparing a materialized search, do not spend time "checking how the repo is organized." Instead, identify the vault root, use only Markdown notes inside it, and write the generated page to the vault's own top-level `<vault>/search/`.
When coverage across multiple folders is needed, describe that as metadata-only summary coverage across selected vault targets, not as fetching or reading source documents.
If some notes contain invalid UTF-8, do not narrow the search scope solely because of that. Continue with the helper's decoding fallback and record which notes had encoding issues.

When the desktop app is available, prefer official CLI listing commands such as `files`, `folders`, `tags`, `properties`, `tasks`, `links`, `backlinks`, `vault`, and `search` to build context without opening note bodies.

### Compose Obsidian-native searches

Obsidian Search is more expressive than plain filesystem search. Prefer the Obsidian syntax when the user wants:

- property queries such as `[status:Draft]`
- grouped expressions such as `tag:#project ([status:Draft] OR [status:Review])`
- path, file, section, block, or task operators
- embedded live results inside a note

Use local grep only for rough prefiltering or when Obsidian-specific semantics are unnecessary.
Do not use grep, `cat`, or similar tools to ingest full note bodies from the vault.

### Create materialized search pages

When the user wants information from the vault, always answer by generating a materialized search note that documents how the retrieval set was produced.

Always place materialized search notes inside the vault's own top-level `search/` directory. Treat that folder as the canonical location for generated search artifacts.

For a combined materialized search page:

```bash
python3 scripts/obsidian_note_tools.py materialize-search \
  /path/to/vault/search/drafts.md \
  --mode both \
  --title "Draft notes" \
  --query '[status:Draft] OR [reviewer:null]' \
  --method semantic \
  --description "Live query plus frozen retrieval snapshot." \
  --results-json /path/to/results.json
```

In `both` mode, the note contains:

- the Obsidian-native query as a live `query` block
- a `Citations` section with quoted text excerpts and links to the cited notes
- a complete `Sources` section listing every cited source reference
- optional method metadata such as `full-text` or `semantic`

For this skill, prefer `--mode both`. The generated information page must contain both `## Search` and `## Citations`.

If the user asks for a materialized search page without naming an output file, choose a concise filename and write it into the vault's own top-level `<vault>/search/`.

For the `Citations` section, include:

- a note link or section-level link to the cited document
- a short quoted excerpt from the source material
- rationale when useful
- score or rank when available
- retrieval method such as `full-text` or `semantic`

Do not write uncited semantic-search summaries into a materialized search page. The `Citations` section must cite source materials with links, and use section-level references such as `[[Projects/Alpha#Background]]` when a section heading is known.
Always provide the full list of cited sources in a dedicated `## Sources` section. Do not provide only example citations or a partial source list.

### Edit Properties safely

Prefer the official CLI when available:

```bash
obsidian property:set name=status value=Draft path="Projects/Alpha.md"
obsidian property:set name=tags value=project type=list path="Projects/Alpha.md"
obsidian property:remove name=obsolete path="Projects/Alpha.md"
obsidian property:read name=status path="Projects/Alpha.md"
```

Use `set-property` as the file-based fallback:

```bash
python3 scripts/obsidian_note_tools.py set-property /path/to/note.md status --value Draft
python3 scripts/obsidian_note_tools.py set-property /path/to/note.md tags --json '["project","active"]'
python3 scripts/obsidian_note_tools.py set-property /path/to/note.md reviewer --null
python3 scripts/obsidian_note_tools.py set-property /path/to/note.md obsolete --remove
```

The script preserves the note body and rewrites only the frontmatter block.

### Use the official CLI

On setups where the `obsidian` CLI depends on the desktop app:

- `obsidian --help` works only when the Obsidian desktop app is running
- `obsidian` CLI calls must run outside the sandbox so the launcher can communicate with the desktop app
- if the app is not running, the launcher prints: `The CLI is unable to find Obsidian. Please make sure Obsidian is running and try again.`

Use the official CLI directly for:

- vault inventory: `obsidian vault`, `obsidian vaults`, `obsidian files`, `obsidian folders`
- graph-style metadata: `obsidian links`, `obsidian backlinks`, `obsidian unresolved`, `obsidian orphans`, `obsidian deadends`
- metadata fields: `obsidian tags`, `obsidian aliases`, `obsidian properties`
- file operations: `obsidian create`, `obsidian append`, `obsidian prepend`, `obsidian move`, `obsidian rename`, `obsidian open`
- search operations: `obsidian search`, `obsidian search:context`, `obsidian search:open`
- app/system inspection: `obsidian commands`, `obsidian hotkeys`, `obsidian plugins`, `obsidian themes`, `obsidian tabs`, `obsidian workspace`

Prefer machine-readable formats when available, especially `format=json`, `format=csv`, or `format=tsv`.

### Use the desktop app when needed

The local `obsidian` CLI depends on the Obsidian desktop app being open. If `obsidian --help` reports that it cannot find Obsidian, start the app first or fall back to the file-based workflows in this skill.

When the user wants the search opened in Obsidian itself, prefer the app's native search or an `obsidian://search?...` URI over trying to emulate every Search feature in shell commands.

## Privacy Rules

- Read only frontmatter Properties, note paths, filenames, tags, and `abstract` callouts.
- Do not read the full text content of vault notes.
- Do not pass full note text to another agent or provider.
- When passing context to another agent or provider, share only the JSON summary from `summarize`.
- Do not stop just because PyYAML is unavailable. The bundled helper script is expected to run in a plain Python environment.
- Do not stop just because some notes contain invalid UTF-8. Continue with replacement decoding and preserve the metadata-only workflow.
- Always use citations from source materials with section-level references in materialized search outputs.
- Always provide a full source list for materialized searches, not just representative examples.
- When the user wants information, do not answer only in chat. Generate the search page in the vault's own top-level `search/` directory and base the answer on that artifact.

## Resources

### `scripts/obsidian_note_tools.py`

Single entry point for metadata-first note inspection, property edits, and materialized search-note creation.

### `references/obsidian-search.md`

Official-search-oriented cheat sheet for grouped queries, property filters, and embedded `query` blocks.

### `references/obsidian-cli.md`

Official CLI command reference distilled from `obsidian --help`, with safe-vs-forbidden guidance for this skill.

### `references/obsidian-notes.md`

Note syntax reference for Properties, callouts, and generated search note structure.
