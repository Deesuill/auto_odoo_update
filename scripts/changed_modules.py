"""Print changed Odoo addon names between two commits, including submodules."""

import argparse
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys


def read_tree(repository, revision, allow_missing=False):
    if revision is None:
        return {}
    result = subprocess.run(["git", "-C", str(repository), "ls-tree", "-rz", "--full-tree", revision], capture_output=True)
    if result.returncode:
        if allow_missing:
            print(f"Cannot read old commit {revision} in {repository}; selecting all current addons there.", file=sys.stderr)
            return {}
        raise RuntimeError(result.stderr.decode(errors="replace").strip())
    entries = {}
    for entry in result.stdout.split(b"\0"):
        if not entry:
            continue
        metadata, filename = entry.split(b"\t", 1)
        mode, kind, object_id = metadata.decode("ascii").split()
        entries[filename.decode("utf-8", errors="surrogateescape")] = (mode, kind, object_id)
    return entries


def changed_modules(repository, before, after, allow_missing_before=False):
    old_tree = read_tree(repository, before, allow_missing=allow_missing_before)
    new_tree = read_tree(repository, after)
    module_roots = {PurePosixPath(path).parent for path in new_tree if PurePosixPath(path).name == "__manifest__.py"}
    modules = set()

    for filename in old_tree.keys() | new_tree.keys():
        if old_tree.get(filename) == new_tree.get(filename):
            continue
        path = PurePosixPath(filename)
        for parent in path.parents:
            if parent in module_roots:
                name = repository.name if parent == PurePosixPath(".") else parent.name
                if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
                    raise ValueError(f"Invalid addon directory name: {parent}")
                modules.add(name)
                break

        new_entry = new_tree.get(filename)
        if new_entry and new_entry[1] == "commit":
            old_entry = old_tree.get(filename)
            old_revision = old_entry[2] if old_entry and old_entry[1] == "commit" else None
            submodule = repository / filename
            # Refuse to silently inspect the parent repository if initialization failed.
            if not (submodule / ".git").exists():
                raise RuntimeError(f"Submodule is not initialized: {submodule}")
            modules.update(changed_modules(submodule, old_revision, new_entry[2], allow_missing_before=True))

    return modules


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--repository", type=Path, default=Path.cwd())
    args = parser.parse_args()
    print(",".join(sorted(changed_modules(args.repository, args.before, args.after))))


if __name__ == "__main__":
    main()
