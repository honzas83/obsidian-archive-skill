# Obsidian CLI Notes

Use this reference for the official `obsidian` command surface in environments where the CLI is available.

## Runtime requirement

On some setups, the launcher only works when the Obsidian desktop app is running. Otherwise it prints:

`The CLI is unable to find Obsidian. Please make sure Obsidian is running and try again.`

For this skill, run `obsidian` CLI commands outside the sandbox so the launcher can communicate with the desktop application.

General form:

```bash
obsidian <command> [options]
obsidian help
obsidian help <command>
obsidian vault=<name> <command> ...
```

Notes from help:

- `vault=<name>` targets a specific vault by name
- `file` resolves by note name like wikilinks
- `path` is exact and should be preferred when precision matters
- most commands default to the active file when `file` or `path` is omitted
- values with spaces must be quoted
- `\n` and `\t` are supported in content values

## Safe commands for this skill

These fit the metadata-first privacy boundary and are preferred when the app is available.

### Vault and filesystem shape

- `vault`
- `vaults`
- `files`
- `folders`
- `file`
- `folder`

### Relationships and graph diagnostics

- `links`
- `backlinks`
- `unresolved`
- `orphans`
- `deadends`
- `outline`
- `wordcount`

### Metadata and structured fields

- `aliases`
- `tags`
- `tag`
- `properties`
- `property:read`
- `property:set`
- `property:remove`
- `tasks`
- `task`

### Search and search-adjacent app actions

- `search`
- `search:context`
- `search:open`
- `bookmark`
- `bookmarks`

### File actions that are compatible with generated search pages

- `create`
- `append`
- `prepend`
- `move`
- `rename`
- `open`

### App inspection and automation

- `commands`
- `command`
- `hotkey`
- `hotkeys`
- `plugins`
- `plugins:enabled`
- `plugin`
- `theme`
- `themes`
- `tabs`
- `workspace`
- `reload`
- `restart`
- `version`

## Commands to avoid for vault content retrieval

These read full note or template bodies and are outside this skill's privacy boundary.

- `read`
- `daily:read`
- `history:read`
- `sync:read`
- `template:read`
- `random:read`

Use them only if the skill is explicitly redesigned to allow full-text reads.

## High-value command examples

### Vault inventory

```bash
obsidian vault
obsidian vaults verbose
obsidian files folder="Projects" ext=md
obsidian folders total
```

### Metadata inspection

```bash
obsidian tags counts format=json
obsidian aliases total
obsidian properties counts sort=count format=json
obsidian property:read name=status path="Projects/Alpha.md"
```

### Safe property edits

```bash
obsidian property:set name=status value=Draft path="Projects/Alpha.md"
obsidian property:set name=reviewed value=true type=checkbox path="Projects/Alpha.md"
obsidian property:remove name=obsolete path="Projects/Alpha.md"
```

### Search and context

```bash
obsidian search query="nuclear posture" format=json
obsidian search query="[pages:>10]" path="Sources" format=json
obsidian search:context query="deterrence" path="Reports" format=json
obsidian search:open query='tag:#project ([status:Draft] OR [reviewer:null])'
```

### Link graph and tasks

```bash
obsidian backlinks path="Projects/Alpha.md" format=json
obsidian links path="Projects/Alpha.md"
obsidian tasks todo format=json
obsidian task path="Projects/Alpha.md" line=42 done
```

## Full command families from local help

The local help exposes these command groups:

- aliases, append, backlinks
- base:create, base:query, base:views, bases
- bookmark, bookmarks
- command, commands
- create
- daily, daily:append, daily:path, daily:prepend, daily:read
- deadends, delete, diff
- file, files, folder, folders
- help
- history, history:list, history:open, history:read, history:restore
- hotkey, hotkeys
- links
- move
- open
- orphans, outline
- plugin, plugin:disable, plugin:enable, plugin:install, plugin:reload, plugin:uninstall
- plugins, plugins:enabled, plugins:restrict
- prepend
- properties, property:read, property:remove, property:set
- random, random:read
- read
- recents, reload, rename, restart
- search, search:context, search:open
- snippet:disable, snippet:enable, snippets, snippets:enabled
- sync, sync:deleted, sync:history, sync:open, sync:read, sync:restore, sync:status
- tab:open, tabs
- tag, tags
- task, tasks
- template:insert, template:read, templates
- theme, theme:install, theme:set, theme:uninstall, themes
- unresolved
- vault, vaults, version, wordcount, workspace
- developer commands: `dev:*`, `devtools`, `eval`

## Guidance for this skill

- Prefer `path=` over `file=` when there is any ambiguity.
- Prefer structured output formats such as `json`, `csv`, or `tsv`.
- Use CLI search for rough vault retrieval, then write the final answer as a generated search note under the vault's top-level `search/` directory.
- Do not use existing notes under `search/` as source material.
- Do not use full-text read commands as a shortcut around the skill's privacy rules.
