#!/usr/bin/env python3
"""Print every file a change touches, as the tree for part 2 of the review report.

usage: file-tree.py <base> <head> [<notes>]     in the repository

notes: a line for each file, tab-separated: path, lines expected (empty: not planned), what it does.
"""
import re
import subprocess
import sys
import unicodedata

TEST = re.compile(r'(^|[/._-])([Tt]ests?|testdata|spec|e2e|fixtures?)([/._-]|$)|[a-z0-9]Tests?[/.]')


def git(option, base, head):
    out = subprocess.check_output(['git', 'diff', '-M', '-z', option, base, head], text=True)
    return iter(out.split('\0')[:-1])


def changes(base, head):
    marks, files = {}, {}
    fields = git('--name-status', base, head)
    for mark in fields:
        path = next(fields)
        if mark[0] in 'RC':
            path = next(fields)
        marks[path] = mark[0]
    fields = git('--numstat', base, head)
    for field in fields:
        added, deleted, path = field.split('\t')
        if not path:  # moved: the old path and the new one follow
            next(fields)
            path = next(fields)
        files[path] = (marks[path], added, deleted)  # '-' for a binary file
    return files


def notes_of(name):
    lines = open(name, encoding='utf-8').read().splitlines()
    rows = [(line.split('\t') + ['', ''])[:3] for line in lines if line.strip()]
    return {path: (expected.strip(), does) for path, expected, does in rows}


def rows_of(paths):
    root = {}
    for path in paths:
        *dirs, name = path.split('/')
        node = root
        for part in dirs:
            node = node.setdefault(part + '/', {})
        node[name] = path

    def walk(node, indent, top):
        items = sorted(node.items(), key=lambda item: (isinstance(item[1], str), item[0]))
        for i, (name, child) in enumerate(items):
            while isinstance(child, dict) and len(child) == 1 and isinstance(next(iter(child.values())), dict):
                (part, child), = child.items()
                name += part
            last = i == len(items) - 1
            yield indent + ('' if top else '└── ' if last else '├── ') + name, child
            if isinstance(child, dict):
                yield from walk(child, indent + ('' if top else '    ' if last else '│   '), False)

    return list(walk(root, '', True))


def width(text):
    return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in text)


def total(files, paths):
    count = lambda i: sum(int(files[p][i]) for p in paths if files[p][i] != '-')
    return f'{len(paths)} files, +{count(1)} -{count(2)}'


def main(base, head, notes_name=None):
    files = changes(base, head)
    notes = notes_of(notes_name) if notes_name else {}
    rows = rows_of(files)
    margin = max((width(text) for text, path in rows if isinstance(path, str)), default=0) + 2
    print(f'git diff -M --numstat {base} {head}\n')
    print(' ' * margin + '       actual  expected  does')
    for text, path in rows:
        if not isinstance(path, str):
            print(text)
            continue
        mark, added, deleted = files[path]
        expected, does = notes.get(path, ('', ''))
        expected = expected or ('no plan' if notes else '')
        line = f"{text}{' ' * (margin - width(text))}[{mark}] {'+' + added:>5} {'-' + deleted:>5}  {expected:>7}  {does}"
        print(line.rstrip())
    tests = [p for p in files if TEST.search(p)]
    print(f'\ncode {total(files, [p for p in files if p not in tests])}; tests {total(files, tests)}')
    for path in notes.keys() - files.keys():
        print(f'in the notes, not in the change: {path}')


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    main(*sys.argv[1:])
