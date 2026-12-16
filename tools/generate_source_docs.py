"""Creates the source code documentation in ``docs/sourcecode``.

The files are read with the ``ast`` module, so neither the program nor
additional packages are needed.

Usage: ``python tools/generate_source_docs.py``
"""

from __future__ import annotations

import ast
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "docs" / "sourcecode"


def _document_python_node(node: ast.AST, prefix: str, level: int) -> Iterator[str]:
    """Yield the documentation of a class or function and its public members."""
    is_class = isinstance(node, ast.ClassDef)
    name = f"{prefix}{node.name}"
    if is_class:
        signature = f"class {name}"
    else:
        returns = f" -> {ast.unparse(node.returns)}" if node.returns else ""
        signature = f"{name}({ast.unparse(node.args)}){returns}"
    text = ast.get_docstring(node)
    if text or is_class:
        yield f"{'#' * level} `{signature}`\n\n{text or ''}".rstrip()
    if is_class:
        for member in node.body:
            if isinstance(member, ast.FunctionDef):
                yield from _document_python_node(member, f"{name}.", level + 1)


def document_python(path: Path, module: str) -> str:
    """Return the documentation of one Python module."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    parts = [f"# `{module}`", ast.get_docstring(tree) or ""]
    for node in tree.body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
            parts.extend(_document_python_node(node, "", 2))
    return "\n\n".join(part for part in parts if part) + "\n"


def main() -> None:
    """Write one Markdown file per module and an index."""
    directory = ROOT / "desktop" / "src" / "desknotes"
    target = TARGET / "desktop"
    target.mkdir(parents=True, exist_ok=True)
    entries = []
    for path in sorted(directory.rglob("*.py")):
        if path.name == "__init__.py":
            continue
        module = path.relative_to(directory).with_suffix("").as_posix().replace("/", ".")
        (target / f"{module}.md").write_text(
            document_python(path, module), encoding="utf-8", newline="\n"
        )
        entries.append(f"* [{module}](desktop/{module}.md)")
    index = "# Source code documentation\n\nCreated by `tools/generate_source_docs.py`.\n\n"
    (TARGET / "README.md").write_text(
        f"{index}## desktop\n\n" + "\n".join(entries) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    main()
