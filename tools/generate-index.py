#!/usr/bin/env python3
import os
import sys
import html
from pathlib import Path
from datetime import datetime

EXCLUDE_DIRS = {".git", ".github", ".idea", ".vscode", "__pycache__", "node_modules"}
EXCLUDE_FILES = {".DS_Store", "Thumbs.db"}

def is_hidden(p: Path) -> bool:
    return any(part.startswith(".") for part in p.parts)

def rel_href(from_dir: Path, target: Path) -> str:
    # URL-ish relative path, always forward slashes
    return target.relative_to(from_dir).as_posix()

def walk_tree(root: Path):
    # Returns a nested dict structure: {"dirs": {name: subtree}, "files": [name,...]}
    def build(node: Path):
        dirs = {}
        files = []
        try:
            entries = sorted(node.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        except PermissionError:
            return {"dirs": {}, "files": []}

        for p in entries:
            if p.name in EXCLUDE_DIRS or p.name in EXCLUDE_FILES:
                continue
            if is_hidden(p):
                continue
            if p.is_dir():
                dirs[p.name] = build(p)
            elif p.is_file():
                if p.name.lower() == "index.html":
                    continue
                files.append(p.name)
        return {"dirs": dirs, "files": files}

    return build(root)

def render_tree(root: Path, tree, base_dir: Path, depth=0):
    # base_dir is where index.html will live; links are relative to it
    indent = "  " * depth
    out = []
    out.append(f'{indent}<ul>')
    # dirs
    for dname, subtree in tree["dirs"].items():
        dpath = root / dname
        # link to directory's own index.html if it exists, else link to the dir itself
        dir_index = dpath / "index.html"
        href_target = dir_index if dir_index.exists() else dpath
        href = html.escape(rel_href(base_dir, href_target))
        label = html.escape(dname + "/")
        out.append(f'{indent}  <li class="dir"><a href="{href}">{label}</a>')
        out.extend(render_tree(dpath, subtree, base_dir, depth + 2))
        out.append(f'{indent}  </li>')
    # files
    for fname in tree["files"]:
        fpath = root / fname
        href = html.escape(rel_href(base_dir, fpath))
        label = html.escape(fname)
        out.append(f'{indent}  <li class="file"><a href="{href}">{label}</a></li>')
    out.append(f'{indent}</ul>')
    return out

def main():
    if len(sys.argv) < 2:
        print("Usage: generate-index.py <root-dir> [<output-index-path>]")
        sys.exit(2)

    root_dir = Path(sys.argv[1]).resolve()
    if not root_dir.is_dir():
        print(f"ERROR: root-dir does not exist or is not a directory: {root_dir}")
        sys.exit(2)

    out_path = Path(sys.argv[2]).resolve() if len(sys.argv) >= 3 else (root_dir / "index.html")
    base_dir = out_path.parent.resolve()  # links relative to where index.html is written

    tree = walk_tree(root_dir)
    body_lines = render_tree(root_dir, tree, base_dir)

    title = f"Index of /{root_dir.name}/"
    generated = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%SZ")

    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)}</title>
  <style>
    body {{ font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; margin: 2rem; line-height: 1.4; }}
    h1 {{ font-size: 1.25rem; margin: 0 0 0.75rem; }}
    .meta {{ color: #666; font-size: 0.9rem; margin-bottom: 1rem; }}
    ul {{ list-style: none; padding-left: 1.1rem; margin: 0.2rem 0; }}
    li {{ margin: 0.15rem 0; }}
    li.dir > a {{ font-weight: 600; }}
    a {{ text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .legend {{ color: #777; font-size: 0.9rem; margin: 0.75rem 0 0; }}
    .wrap {{ max-width: 70rem; }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>{html.escape(title)}</h1>
    <div class="meta">Generated {generated} (UTC)</div>
    {os.linesep.join(body_lines)}
    <div class="legend">Folders are shown with a trailing “/”.</div>
  </div>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(doc, encoding="utf-8")
    print(f"Wrote {out_path}")

if __name__ == "__main__":
    main()
