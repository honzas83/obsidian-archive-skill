# Obsidian Note Structure Notes

Use this reference for note syntax details that affect file generation or parsing.

## Properties

Obsidian Properties are stored in YAML frontmatter at the top of the note. In Markdown form, they appear inside a leading `---` block.

Typical examples:

```markdown
---
status: Draft
tags:
  - project
  - active
reviewer:
---
```

Prefer valid YAML values:

- strings
- numbers
- booleans
- arrays
- objects
- null

When editing properties programmatically, rewrite only the frontmatter block and leave the body unchanged.

## Abstract callout

The `abstract` callout uses standard callout syntax:

```markdown
> [!abstract]
> Short summary text here.
```

It can also include a custom title:

```markdown
> [!abstract] Summary
> Short summary text here.
```

When extracting an abstract, gather only the contiguous quoted lines that belong to the callout.

## Search-result notes

Use a `query` code block to embed live search results:

````markdown
```query
[status:Draft] OR path:"Projects/"
```
````

This is better than copying static search output into a note because it stays current.

For frozen materialised results, use a normal Markdown structure with a heading, optional methodology note, a `## Search` section, and a `## Citations` section where every item cites its source note and section.

For the preferred combined form, put the live `query` block under `## Search` first and the cited result list under `## Citations` after it.
After the result list, add a `## Sources` section with the full set of cited section-level references.

For this skill, store generated materialised-search notes under the vault's own top-level `search/` directory.

Example:

```markdown
# Related notes for Alpha

Method: semantic

1. [[Projects/Alpha]]
   Link: [[Projects/Alpha#Background]]
   Citation: "Short supporting excerpt."
   Rationale: overlaps with the planning topic.

## Sources

- [[Projects/Alpha#Background]]
```

## Markdown scope

When creating new notes for search results, keep them minimal:

1. Optional frontmatter only if the user wants properties on the generated note.
2. A title heading if helpful.
3. A short explanatory sentence if the query needs context.
4. One `query` block.

## Source notes

Derived from the official Obsidian help pages:

- [Basic syntax](https://obsidian.md/help/syntax)
- [Advanced syntax](https://obsidian.md/help/advanced-syntax)
- [Properties](https://obsidian.md/help/properties)
