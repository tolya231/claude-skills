#!/usr/bin/env python3
"""Проверяет ссылки `path:line` и якоря внутренних ссылок в отчёте о кейсах."""

import argparse
import re
import sys
from pathlib import Path

REF = re.compile(r"`([^`\s:]+\.[A-Za-z0-9]{1,8}):(\d+)`")
LINK = re.compile(r"\]\(#([^)]+)\)")
ANCHOR = re.compile(r'<a id="([^"]+)"\s*>')


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()

    root = args.root.resolve()
    text = args.report.read_text(encoding="utf-8")

    problems: list[str] = []
    seen: set[tuple[str, int]] = set()
    files: set[str] = set()

    for path, line in REF.findall(text):
        number = int(line)
        if (path, number) in seen:
            continue
        seen.add((path, number))
        files.add(path)

        clean = path[2:] if path.startswith("./") else path
        target = Path(clean) if Path(clean).is_absolute() else root / clean
        if not target.is_file():
            problems.append(f"нет файла: {path}:{number}")
            continue

        total = sum(1 for _ in target.open(encoding="utf-8", errors="replace"))
        if number < 1 or number > total:
            problems.append(f"строка вне файла: {path}:{number} (в файле {total})")

    anchors = ANCHOR.findall(text)
    targets = set(LINK.findall(text))
    for anchor in {a for a in anchors if anchors.count(a) > 1}:
        problems.append(f"якорь встречается больше одного раза: #{anchor}")
    for target in sorted(targets - set(anchors)):
        problems.append(f"нет якоря для ссылки: #{target}")

    print(f"ссылок на файлы: {len(seen)}, файлов: {len(files)}, "
          f"внутренних ссылок: {len(targets)}, проблем: {len(problems)}")
    for problem in problems:
        print(f"  {problem}")

    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
