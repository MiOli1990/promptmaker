#!/usr/bin/env python3
"""Local preservation and read tools. Python 3.11+, standard library only.

No network, Git, package installation, semantic wiki writes, or query logs.
Source receipts verify retained bytes, not truth or completeness of evidence.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
import unicodedata
from urllib.parse import urlencode, quote


REPRESENTATIONS = {"original_file", "web_snapshot", "transcript", "supplied_text", "data_export"}
EXCLUDED_DIRECTORIES = {".obsidian", ".git", "node_modules", "__pycache__", ".cache", "cache", "caches", "dist", "build", "out"}


def non_generated_path(path: Path) -> Path:
    path = checked_path(path)
    if any(part.casefold() in EXCLUDED_DIRECTORIES for part in path.parts):
        raise ValueError("wiki content and archives cannot be in application metadata, cache or generated directories")
    return path


def bounded_bytes(path: Path, max_bytes: int) -> bytes:
    path = checked_path(path)
    if path.stat().st_size > max_bytes:
        raise ValueError("file exceeds read bound; use an explicit larger bound or sequential source reading")
    with path.open("rb") as stream:
        data = stream.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError("file grew beyond read bound")
    return data


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_identity(path: Path) -> tuple[str, int]:
    digest, size = hashlib.sha256(), 0
    with checked_path(path).open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def is_link(path: Path) -> bool:
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def checked_path(path: Path) -> Path:
    """Reject link/junction components, including a dangling final link."""
    path = Path(os.path.abspath(path))
    for component in [*reversed(path.parents), path]:
        if os.path.lexists(component) and is_link(component):
            raise ValueError(f"link or reparse point is not allowed: {component}")
    return path


def beneath(root: Path, relative: str) -> Path:
    part = Path(relative)
    if not relative or ":" in relative or part.is_absolute() or part.drive or ".." in part.parts:
        raise ValueError("expected a relative path without traversal")
    root = checked_path(root)
    path = checked_path(root / part)
    if not path.is_relative_to(root) or path == root:
        raise ValueError("path must name a file beneath the selected root")
    return path


def immutable_write(path: Path, data: bytes) -> None:
    checked_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    checked_path(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".capture-", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        temporary.write_bytes(data)
        if temporary.read_bytes() != data:
            raise ValueError("temporary receipt verification failed")
        publish(temporary, path, (sha(data), len(data)))
    finally:
        temporary.unlink(missing_ok=True)


def publish(temporary: Path, target: Path, identity: tuple[str, int]) -> None:
    """Atomic no-overwrite publication on filesystems supporting hard links."""
    checked_path(target)
    try:
        os.link(temporary, target)
    except FileExistsError:
        pass
    if file_identity(target) != identity:
        raise ValueError(f"existing preserved content differs: {target}")


def source_archive(archive: Path) -> Path:
    archive = non_generated_path(archive)
    for parent in [archive, *archive.parents]:
        if (parent / "PACKAGE_MANIFEST.json").exists() or (parent / ".codex-plugin/plugin.json").exists():
            raise ValueError("source archive cannot be inside a package or plugin tree")
    return archive


def validate_metadata(metadata: dict) -> None:
    if not isinstance(metadata, dict):
        raise ValueError("source metadata must be a JSON object")
    for key in ("source_id", "origin", "representation", "coverage", "method", "confidentiality"):
        if not isinstance(metadata.get(key), str) or not metadata[key].strip():
            raise ValueError(f"source metadata requires nonempty {key}")
    if metadata["representation"] not in REPRESENTATIONS:
        raise ValueError("a summary is not a preserved source representation")


def preserve(source: Path, archive: Path, metadata: dict) -> dict:
    validate_metadata(metadata)
    source = checked_path(source)
    digest, size = file_identity(source)
    if not size:
        raise ValueError("an empty file cannot establish source preservation")
    if metadata.get("expected_sha256", digest) != digest:
        raise ValueError("source differs from the expected SHA-256")
    archive = source_archive(archive)
    relative = f"objects/{digest}"
    target = beneath(archive, relative)
    # Reuse identical bytes; never overwrite an earlier source version.
    target.parent.mkdir(parents=True, exist_ok=True)
    checked_path(target)
    with tempfile.NamedTemporaryFile(dir=target.parent, prefix=".capture-", delete=False) as retained:
        temporary = Path(retained.name)
    try:
        with checked_path(source).open("rb") as original, temporary.open("wb") as retained:
            shutil.copyfileobj(original, retained, length=1024 * 1024)
        if file_identity(temporary) != (digest, size) or file_identity(source) != (digest, size):
            raise ValueError("source changed during capture; no object or receipt published")
        publish(temporary, target, (digest, size))
    finally:
        temporary.unlink(missing_ok=True)
    receipt = {
        "schema": "prompt-maker-source/1",
        "metadata": metadata,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "input_path": str(source),
        "preserved_relative_path": relative,
        "sha256": digest,
        "bytes": size,
        "byte_verification": "passed",
        "traceability_review": "required_before_dependent_completion",
    }
    encoded = (json.dumps(receipt, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    receipt_path = beneath(archive, f"records/{sha(encoded)}.json")
    immutable_write(receipt_path, encoded)
    return {"receipt": str(receipt_path), "preserved_path": str(target), **receipt}


def verify(archive: Path) -> dict:
    archive = checked_path(archive)
    records = beneath(archive, "records")
    if not records.is_dir():
        raise ValueError("no preservation receipts found")
    results = []
    for path in sorted(records.glob("*.json")):
        try:
            raw = bounded_bytes(path, 1_000_000)
            if path.stem != sha(raw):
                raise ValueError("receipt bytes differ from their identity")
            receipt = json.loads(raw)
            if not isinstance(receipt, dict):
                raise ValueError("receipt must be a JSON object")
            if receipt.get("schema") != "prompt-maker-source/1":
                raise ValueError("unknown receipt schema")
            validate_metadata(receipt["metadata"])
            target = beneath(archive, receipt["preserved_relative_path"])
            if file_identity(target) != (receipt["sha256"], receipt["bytes"]):
                raise ValueError("preserved source bytes changed")
            results.append({"receipt": str(path), "source_id": receipt["metadata"]["source_id"], "ok": True})
        except (OSError, ValueError, KeyError, TypeError) as error:
            results.append({"receipt": str(path), "ok": False, "error": str(error)})
    if not results:
        raise ValueError("no preservation receipts found")
    return {"ok": all(row["ok"] for row in results), "scope": "listed receipts and retained bytes only", "results": results}


def read(root: Path, relative: str, max_bytes: int = 1_000_000) -> dict:
    path = non_generated_path(beneath(root, relative))
    data = bounded_bytes(path, max_bytes)
    return {"path": relative, "sha256": sha(data), "bytes": len(data), "text": data.decode("utf-8")}


def tokens(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", text).casefold())


def collect(root: Path, max_files: int = 500, max_bytes: int = 1_000_000) -> tuple[list, list]:
    root = non_generated_path(root)
    if not root.is_dir():
        raise ValueError("search root is not an accessible directory")
    pages, issues = [], []
    seen = 0
    def walk_error(error):
        issues.append({"path": error.filename, "error": str(error)})
    for directory, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
        dirs.sort()
        for name in list(dirs):
            path = Path(directory) / name
            if name.casefold() in EXCLUDED_DIRECTORIES:
                dirs.remove(name)
            else:
                try:
                    if is_link(path):
                        dirs.remove(name)
                        issues.append({"path": str(path), "error": "link or reparse directory skipped"})
                except OSError as error:
                    dirs.remove(name)
                    issues.append({"path": str(path), "error": str(error)})
        for name in sorted(files):
            if Path(name).suffix.lower() != ".md":
                continue
            seen += 1
            if seen > max_files:
                issues.append({"error": "file bound reached; narrow the root or explicitly increase the bound"})
                break
            relative = (Path(directory) / name).relative_to(root).as_posix()
            try:
                page = read(root, relative, max_bytes)
                pages.append(page)
            except (OSError, ValueError) as error:
                issues.append({"path": relative, "error": str(error)})
        if seen > max_files:
            break
    return pages, issues


def search(root: Path, query: str, limit: int = 5, max_files: int = 500, max_bytes: int = 1_000_000) -> dict:
    terms = set(tokens(query))
    if not terms:
        raise ValueError("query needs at least one word")
    raw_pages, issues = collect(root, max_files, max_bytes)
    pages = []
    for page in raw_pages:
        counts = Counter(tokens(page['path'] + '\n' + page['text']))
        pages.append((page, counts, sum(counts.values())))
    average = sum(length for _, _, length in pages) / max(1, len(pages)) or 1
    frequency = {term: sum(term in counts for _, counts, _ in pages) for term in terms}
    hits = []
    for page, counts, length in pages:
        score = 0.0
        for term in terms:
            count = counts[term]
            if count:
                inverse = math.log(1 + (len(pages) - frequency[term] + 0.5) / (frequency[term] + 0.5))
                score += inverse * count * 2.2 / (count + 1.2 * (0.25 + 0.75 * length / average))
        if score:
            lines = page["text"].splitlines()
            matches = [index for index, line in enumerate(lines) if terms.intersection(tokens(line))]
            line = matches[0] if matches else None
            hits.append({"path": page["path"], "sha256": page["sha256"], "score": round(score, 6),
                         "match_type": "body" if line is not None else "path_only",
                         "line": line + 1 if line is not None else None,
                         "snippet": "\n".join(lines[line:line + 3])[:600] if line is not None else None})
    hits.sort(key=lambda row: (-row["score"], row["path"]))
    return {"hits": hits[:limit], "searched_files": len(pages), "complete_within_selected_root": not issues,
            "issues": issues, "authority": "discovery only; read selected notes and verify their sources"}


def resolve_wiki(wiki_id: str, registry: Path) -> Path:
    """Resolve identity only; approval and source authority belong to the agent."""
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,63}', wiki_id):
        raise ValueError('wiki ID must be a short alphanumeric name with optional dots, underscores or hyphens')
    raw = json.loads(bounded_bytes(registry, 1_000_000).decode('utf-8-sig'))
    if not isinstance(raw, dict) or raw.get('schema') != 'prompt-maker-wikis/1':
        raise ValueError('unrecognized wiki registry')
    wikis = raw.get('wikis')
    if not isinstance(wikis, dict) or not isinstance(wikis.get(wiki_id), dict):
        raise ValueError(f'unknown wiki ID: {wiki_id}')
    locator = wikis[wiki_id].get('root')
    if not isinstance(locator, str) or not Path(locator).is_absolute():
        raise ValueError('registered wiki root must be an absolute path')
    return checked_path(Path(locator))


def obsidian_link(root: Path, note: str | None = None, vault_id: str | None = None) -> dict:
    """Prepare only a non-writing open URI; never invoke new/append/overwrite."""
    root = non_generated_path(root)
    if not root.is_dir():
        raise ValueError('wiki root is not an accessible directory')
    if vault_id and not re.fullmatch(r'[a-fA-F0-9]{16}', vault_id):
        raise ValueError('expected the exact registered Obsidian vault ID')
    if note:
        target = non_generated_path(beneath(root, note))
        if not target.is_file():
            raise ValueError('requested note does not exist')
        parameters = {'vault': vault_id, 'file': target.relative_to(root).as_posix()} if vault_id else {'path': str(target)}
    elif vault_id:
        parameters = {'vault': vault_id}
    else:
        return {'uri': 'obsidian://choose-vault', 'root': str(root),
                'state': 'open_existing_folder_as_vault_required', 'wiki_modified': False,
                'instruction': 'Open this exact existing folder as a vault; do not create a duplicate or import demo notes.'}
    return {'uri': 'obsidian://open?' + urlencode(parameters, quote_via=quote), 'root': str(root),
            'state': 'open_link_prepared_registration_and_UI_not_verified', 'wiki_modified': False}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("preserve")
    p.add_argument("source", type=Path)
    p.add_argument("--archive-root", required=True, type=Path)
    p.add_argument("--metadata", required=True, type=Path, help="JSON source provenance; see operations reference")
    p = commands.add_parser("verify")
    p.add_argument("--archive-root", required=True, type=Path)
    for name in ("read", "search", "obsidian"):
        p = commands.add_parser(name)
        selector = p.add_mutually_exclusive_group(required=True)
        selector.add_argument("--root", type=Path)
        selector.add_argument("--wiki", help="exact wiki ID in the explicit registry")
        p.add_argument("--registry", type=Path)
        p.add_argument("--max-bytes", type=int, default=1_000_000)
        if name == "read":
            p.add_argument("path")
        elif name == "search":
            p.add_argument("query")
            p.add_argument("--limit", type=int, default=5)
            p.add_argument("--max-files", type=int, default=500)
        else:
            p.add_argument("--note")
            p.add_argument("--vault-id")
    args = parser.parse_args()
    try:
        if getattr(args, 'wiki', None):
            if not args.registry:
                raise ValueError('--wiki requires an explicit --registry')
            args.root = resolve_wiki(args.wiki, args.registry)
        elif getattr(args, 'registry', None):
            raise ValueError('--registry is used with --wiki, not --root')
        if any(getattr(args, key, 1) < 1 for key in ("max_bytes", "limit", "max_files")):
            raise ValueError("bounds must be positive")
        if args.command == "preserve":
            result = preserve(args.source, args.archive_root, json.loads(bounded_bytes(args.metadata, 256_000).decode("utf-8-sig")))
        elif args.command == "verify":
            result = verify(args.archive_root)
        elif args.command == "read":
            result = read(args.root, args.path, args.max_bytes)
        elif args.command == "obsidian":
            result = obsidian_link(args.root, args.note, args.vault_id)
        else:
            result = search(args.root, args.query, args.limit, args.max_files, args.max_bytes)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if result.get("ok") is False:
            raise SystemExit(1)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"ok": False, "error": str(error)}, ensure_ascii=False))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
