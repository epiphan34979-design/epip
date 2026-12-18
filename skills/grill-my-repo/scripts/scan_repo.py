"""List Python symbols without importing the target."""
import ast
import json
import os
import sys
from pathlib import Path

SKIP = {"node_modules", "venv", "__pycache__", "vendor", "build", "dist"}


def scan(root):
    for folder, dirs, files in os.walk(root):
        base = Path(folder)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP
                         and not (base / d).is_symlink()
                         and not getattr(os.path, "isjunction", lambda p: False)(base / d))
        for name in sorted(files):
            path = base / name
            if name.startswith(".") or not name.endswith(".py") or path.is_symlink():
                continue
            label = path.relative_to(root).as_posix()
            try:
                if not path.is_file() or path.stat().st_size > 512_000:
                    continue
                tree = ast.parse(path.read_bytes())
            except (SyntaxError, ValueError, RecursionError, OSError) as exc:
                yield {"file": label, "skipped": type(exc).__name__}
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    yield {"file": label, "symbol": node.name, "line": node.lineno}


if __name__ == "__main__":
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit("Usage: scan_repo.py DIRECTORY")
    for item in scan(Path(sys.argv[1]).resolve()):
        print(json.dumps(item))
