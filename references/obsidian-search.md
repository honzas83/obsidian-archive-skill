# Obsidian Search Notes

Use this reference when the task depends on Obsidian Search semantics rather than simple text matching.

## Core rules

- Bare words are combined with logical AND.
- Use `OR` for alternatives.
- Use parentheses for grouped expressions and nested logic.
- Use quotes for exact phrases.
- Use `/.../` for JavaScript-flavored regular expressions.
- Prefix a term with `-` to exclude it.
- Use brackets or quotes around `<` and `>` comparisons in property searches, for example `[pages:>10]` or `[duration:<5]`.

## Property queries

Properties can be searched directly:

- `[aliases]`
- `[status:Draft]`
- `[reviewer:null]`
- `[status:Draft OR Published]`
- `[pages:>10]`
- `[pages:<500]`
- `meeting [duration:>5]`
- `meeting [duration:<5]`

Both the property name and the value can participate in grouped expressions.

Useful property patterns:

- `[property]` finds notes where the property exists
- `[property:value]` finds notes where the property matches a value
- `[property:null]` finds notes where the property exists but has no value
- `[property:>X]` and `[property:<X]` filter numeric values

## Useful operators

- `file:` match filenames
- `path:` match file paths
- `content:` force content matching
- `match-case:` force case-sensitive matching
- `ignore-case:` force case-insensitive matching
- `tag:` match tags
- `line:` require a match on the same line
- `section:` constrain to a heading section
- `block:` constrain to a Markdown block
- `task:` task block matching
- `task-todo:` open tasks
- `task-done:` completed tasks

Examples:

- `file:2024`
- `path:"Projects/Alpha"`
- `content:"planning review"`
- `tag:#project`
- `line:(draft review)`
- `section:(alpha roadmap)`
- `block:(risk owner)`
- `task:(call OR email)`
- `task-todo:review`
- `task-done:publish`
- `match-case:API`
- `ignore-case:ikea`

Nested expressions are supported with several operators, for example:

- `task:(call OR email)`
- `section:(draft OR review)`
- `block:(risk owner)`

## Embedded search results

To create a note that displays live search results, use a query code block:

````markdown
```query
[status:Draft] OR tag:#inbox
```
````

This is the preferred way to create a reusable "search results page" inside the vault.

For this skill, generated search artifacts belong in the vault's own top-level `search/` directory.

## Materialised searches

Use a materialised search note when the vault should contain an explicit record of the retrieval logic or retrieval output.

Three valid forms:

1. Live query reference
   Record the Obsidian Search expression and embed it with a `query` block.
2. Frozen cited results
   Record the retrieval method, the user intent, and a list of results where each item cites the source note and section that justified its inclusion.
3. Combined page
   Store both the live Obsidian query and the frozen cited result snapshot in the same note.

For frozen or combined pages, always include:

- a `## Search` section with the live Obsidian query
- a `## Citations` section with quoted excerpts and links to the cited notes
- a complete `## Sources` section that lists every cited section-level source reference

Recommended fields for frozen results:

- rank
- score
- source
- section
- citation excerpt
- rationale
- retrieval method

Prefer section-level wiki links or equivalent references such as:

- `[[Projects/Alpha#Background]]`
- `Projects/Alpha.md#Background`

When the result came from full-text or semantic retrieval instead of Obsidian Search, prefer a combined page or a frozen cited-results note over pretending the result came from a native Obsidian query alone.

## URI support

Obsidian supports `obsidian://search?vault=...&query=...` to open Search in the desktop app. Use this when the user wants the app focused on a search expression rather than a note written to disk.

## Source notes

Derived from the official Obsidian Search help and Obsidian URI help:

- [Search](https://obsidian.md/help/plugins/search)
- [Obsidian URI](https://obsidian.md/help/Extending%20Obsidian/Obsidian%20URI)
