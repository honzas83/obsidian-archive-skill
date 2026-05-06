#!/usr/bin/env python3
"""
Metadata-first helpers for Obsidian Markdown notes.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover
    yaml = None


@dataclass
class ParsedNote:
    path: Path
    frontmatter: dict[str, Any]
    body: str
    encoding_errors: bool = False


def parse_scalar(value: str) -> Any:
    lowered = value.lower()
    if lowered in {"null", "~"}:
        return None
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        pass
    return value


def simple_yaml_load(text: str) -> dict[str, Any]:
    result: dict[str, Any] = {}
    current_key: str | None = None

    for raw_line in text.splitlines():
        if not raw_line.strip():
            continue
        if raw_line.startswith("  - "):
            if current_key is None:
                raise ValueError("List item found before a key in frontmatter")
            current_value = result.get(current_key)
            if current_value is None:
                current_value = []
                result[current_key] = current_value
            if not isinstance(current_value, list):
                raise ValueError(f"Key '{current_key}' cannot mix scalar and list values")
            current_value.append(parse_scalar(raw_line[4:].strip()))
            continue
        if raw_line.startswith("  "):
            raise ValueError("Nested YAML objects are not supported without PyYAML")
        if ":" not in raw_line:
            raise ValueError(f"Invalid frontmatter line: {raw_line}")
        key, raw_value = raw_line.split(":", 1)
        key = key.strip()
        value = raw_value.strip()
        current_key = key
        if value == "":
            result[key] = None
        else:
            result[key] = parse_scalar(value)

    return result


def dump_scalar(value: Any) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, (int, float)):
        return str(value)
    return json.dumps(str(value), ensure_ascii=False)


def simple_yaml_dump(data: dict[str, Any]) -> str:
    lines: list[str] = []
    for key, value in data.items():
        if isinstance(value, list):
            lines.append(f"{key}:")
            for item in value:
                lines.append(f"  - {dump_scalar(item)}")
        else:
            lines.append(f"{key}: {dump_scalar(value)}")
    return "\n".join(lines)


def yaml_load_mapping(text: str) -> dict[str, Any]:
    if yaml is not None:
        parsed = yaml.safe_load(text) or {}
        if not isinstance(parsed, dict):
            raise ValueError("Frontmatter must be a YAML mapping")
        return parsed
    return simple_yaml_load(text)


def yaml_dump_mapping(data: dict[str, Any]) -> str:
    if yaml is not None:
        return yaml.safe_dump(
            data,
            sort_keys=False,
            allow_unicode=False,
        ).strip()
    return simple_yaml_dump(data)


def ensure_search_directory(path: Path) -> Path:
    if path.parent.name != "search":
        raise ValueError("Materialised searches must be written inside the vault's search/ directory")
    return path


def read_text(path: Path) -> tuple[str, bool]:
    raw = path.read_bytes()
    try:
        return raw.decode("utf-8"), False
    except UnicodeDecodeError:
        return raw.decode("utf-8", errors="replace"), True


def write_text(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def parse_note(path: Path) -> ParsedNote:
    text, encoding_errors = read_text(path)

    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            raw_frontmatter = text[4:end]
            parsed = yaml_load_mapping(raw_frontmatter)
            body = text[end + 5 :]
            return ParsedNote(
                path=path,
                frontmatter=parsed,
                body=body,
                encoding_errors=encoding_errors,
            )

    return ParsedNote(path=path, frontmatter={}, body=text, encoding_errors=encoding_errors)


def dump_note(note: ParsedNote) -> str:
    frontmatter_text = ""
    if note.frontmatter:
        frontmatter_text = yaml_dump_mapping(note.frontmatter).strip()

    body = note.body[1:] if note.body.startswith("\n") else note.body
    if frontmatter_text:
        return f"---\n{frontmatter_text}\n---\n\n{body}"
    return body


def extract_title(path: Path, body: str) -> str:
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return path.stem


def extract_abstract(body: str) -> str | None:
    lines = body.splitlines()

    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped.lower().startswith("> [!abstract]"):
            continue

        collected: list[str] = []
        cursor = index + 1
        while cursor < len(lines):
            current = lines[cursor]
            current_stripped = current.strip()
            if not current_stripped.startswith(">"):
                break

            payload = current_stripped[1:].lstrip()
            if payload.lower().startswith("[!"):
                break
            collected.append(payload)
            cursor += 1

        abstract = "\n".join(part.rstrip() for part in collected).strip()
        return abstract or None

    return None


def iter_markdown_files(target: Path, pattern: str | None) -> list[Path]:
    if target.is_file():
        return [target]

    files = sorted(path for path in target.rglob("*.md") if path.is_file())
    if pattern:
        files = [path for path in files if fnmatch.fnmatch(path.name, pattern)]
    return files


def make_summary(root: Path, path: Path) -> dict[str, Any]:
    note = parse_note(path)
    abstract = extract_abstract(note.body)
    relative_path = path.relative_to(root) if root.is_dir() else path.name

    return {
        "path": str(relative_path),
        "title": extract_title(path, note.body),
        "properties": note.frontmatter,
        "abstract": abstract,
        "body_lines": len(note.body.splitlines()),
        "body_chars": len(note.body),
        "has_abstract": abstract is not None,
        "encoding_errors": note.encoding_errors,
    }


def gather_summary_files(targets: list[str], pattern: str | None) -> list[tuple[Path, Path]]:
    gathered: list[tuple[Path, Path]] = []
    seen: set[Path] = set()
    for raw_target in targets:
        target = Path(raw_target).expanduser().resolve()
        for path in iter_markdown_files(target, pattern):
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            gathered.append((target, resolved))
    return gathered


def command_summarize(args: argparse.Namespace) -> int:
    gathered = gather_summary_files(args.targets, args.path_glob)
    summaries = [make_summary(root, path) for root, path in gathered]

    if args.has_abstract:
        summaries = [item for item in summaries if item["has_abstract"]]

    if args.format == "json":
        json.dump(summaries, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
        return 0

    for item in summaries:
        print(f"- {item['path']}")
        print(f"  title: {item['title']}")
        print(f"  has_abstract: {str(item['has_abstract']).lower()}")
        print(f"  encoding_errors: {str(item['encoding_errors']).lower()}")
        print(f"  body_lines: {item['body_lines']}")
        print(f"  properties: {json.dumps(item['properties'], ensure_ascii=False)}")
        if item["abstract"] is not None:
            print("  abstract:")
            for line in str(item["abstract"]).splitlines():
                print(f"    {line}")
    return 0


def parse_property_value(args: argparse.Namespace) -> Any:
    if args.remove:
        return None
    if args.null:
        return None
    if args.json is not None:
        return json.loads(args.json)
    if args.value is not None:
        return args.value
    raise ValueError("Provide one of --value, --json, --null, or --remove")


def command_set_property(args: argparse.Namespace) -> int:
    path = Path(args.note).expanduser().resolve()
    note = parse_note(path)

    if args.remove:
        note.frontmatter.pop(args.property_name, None)
    else:
        note.frontmatter[args.property_name] = parse_property_value(args)

    write_text(path, dump_note(note))
    return 0


def load_results(path: Path) -> list[dict[str, Any]]:
    text, _ = read_text(path)
    data = json.loads(text)
    if not isinstance(data, list):
        raise ValueError("Results JSON must decode to a list")
    normalized: list[dict[str, Any]] = []
    for index, item in enumerate(data, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Result {index} must be an object")
        normalized.append(item)
    return normalized


def source_reference(item: dict[str, Any]) -> str:
    section = item.get("section")
    if section:
        return str(section).strip()
    source = item.get("source") or item.get("path") or item.get("note")
    if source is None:
        raise ValueError("Each result must include 'source', 'path', or 'note'")
    return str(source).strip()


def collect_sources(results: list[dict[str, Any]]) -> list[str]:
    seen: set[str] = set()
    sources: list[str] = []
    for item in results:
        reference = source_reference(item)
        if reference in seen:
            continue
        seen.add(reference)
        sources.append(reference)
    return sources


def citation_link(item: dict[str, Any]) -> str:
    section = item.get("section")
    if section:
        return str(section).strip()
    source = item.get("source") or item.get("path") or item.get("note")
    if source is None:
        raise ValueError("Each result must include 'source', 'path', or 'note'")
    return str(source).strip()


def format_materialized_citations(results: list[dict[str, Any]]) -> list[str]:
    lines: list[str] = []
    for index, item in enumerate(results, start=1):
        source = str(item.get("source") or item.get("path") or item.get("note") or "UNKNOWN")
        lines.append(f"{index}. {source}")
        lines.append(f"   Link: {citation_link(item)}")

        score = item.get("score")
        if score is not None:
            lines.append(f"   Score: {score}")

        method = item.get("method")
        if method:
            lines.append(f"   Method: {method}")

        citation = item.get("citation") or item.get("excerpt") or item.get("quote")
        if citation:
            lines.append(f'   Citation: "{str(citation).strip()}"')

        rationale = item.get("rationale") or item.get("why")
        if rationale:
            lines.append(f"   Rationale: {str(rationale).strip()}")

    return lines


def command_materialize_search(args: argparse.Namespace) -> int:
    output = Path(args.output).expanduser().resolve()
    output = ensure_search_directory(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    if output.exists() and not args.overwrite:
        raise FileExistsError(f"{output} already exists; pass --overwrite to replace it")

    lines: list[str] = []

    if args.frontmatter_json:
        data = json.loads(args.frontmatter_json)
        if not isinstance(data, dict):
            raise ValueError("--frontmatter-json must decode to an object")
        dumped = yaml_dump_mapping(data).strip()
        lines.extend(["---", dumped, "---", ""])

    if args.title:
        lines.extend([f"# {args.title}", ""])

    if args.description:
        lines.extend([args.description, ""])

    if args.mode in {"results", "both"} and not args.results_json:
        raise ValueError("--results-json is required when --mode is results or both")
    if args.mode in {"query", "both"} and not args.query:
        raise ValueError("--query is required when --mode is query or both")

    if args.mode in {"query", "both"}:
        lines.extend(["## Search", "", "```query", args.query, "```", ""])
    if args.mode in {"results", "both"}:
        results = load_results(Path(args.results_json).expanduser().resolve())
        if args.method:
            lines.extend([f"Method: {args.method}", ""])
        lines.extend(["## Citations", ""])
        lines.extend(format_materialized_citations(results))
        lines.extend(["", "## Sources", ""])
        for reference in collect_sources(results):
            lines.append(f"- {reference}")
        lines.append("")

    write_text(output, "\n".join(lines))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Helpers for Obsidian Markdown notes")
    subparsers = parser.add_subparsers(dest="command", required=True)

    summarize = subparsers.add_parser(
        "summarize",
        help="Summarize note metadata and abstract callouts without printing full bodies",
    )
    summarize.add_argument(
        "targets",
        nargs="+",
        help="One or more vault directories, folders, or Markdown notes",
    )
    summarize.add_argument("--path-glob", help="Filter note filenames with a glob")
    summarize.add_argument(
        "--format",
        choices=("pretty", "json"),
        default="pretty",
        help="Output format",
    )
    summarize.add_argument(
        "--has-abstract",
        action="store_true",
        help="Return only notes that contain an abstract callout",
    )
    summarize.set_defaults(func=command_summarize)

    set_property = subparsers.add_parser(
        "set-property",
        help="Set, null out, or remove a frontmatter property",
    )
    set_property.add_argument("note", help="Path to the Markdown note")
    set_property.add_argument("property_name", help="Frontmatter property to update")
    value_group = set_property.add_mutually_exclusive_group(required=True)
    value_group.add_argument("--value", help="Plain string value")
    value_group.add_argument("--json", help="JSON value for arrays, objects, booleans, numbers")
    value_group.add_argument("--null", action="store_true", help="Set the property to YAML null")
    value_group.add_argument("--remove", action="store_true", help="Delete the property")
    set_property.set_defaults(func=command_set_property)

    materialize_search = subparsers.add_parser(
        "materialize-search",
        help="Create a materialised search note from an Obsidian query or cited result set",
    )
    materialize_search.add_argument("output", help="Output Markdown file path")
    materialize_search.add_argument(
        "--mode",
        choices=("query", "results", "both"),
        required=True,
        help="Write a live query note, a frozen cited results note, or both together",
    )
    materialize_search.add_argument("--query", help="Obsidian search query for query mode")
    materialize_search.add_argument("--results-json", help="JSON file containing cited results")
    materialize_search.add_argument("--method", help="Retrieval method label such as full-text or semantic")
    materialize_search.add_argument("--title", help="Optional H1 title")
    materialize_search.add_argument("--description", help="Optional explanatory paragraph")
    materialize_search.add_argument(
        "--frontmatter-json",
        help="Optional JSON object to serialize as YAML frontmatter",
    )
    materialize_search.add_argument("--overwrite", action="store_true", help="Replace existing file")
    materialize_search.set_defaults(func=command_materialize_search)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
