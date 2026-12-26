#!/usr/bin/env python3
"""Course materials organizer.

Copy files from a source directory into a destination directory organised as
``<course>/<date>/<filename>``.  The course name is the part before the first
underscore in the file name; a date in YYYY-MM-DD or YYYYMMDD form is required
for classification.  Files whose date cannot be detected are copied to
``_未分类/_未识别日期/`` without modification.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
from dataclasses import dataclass
from pathlib import Path

DATE_PATTERN = re.compile(r"(?<!\d)(20\d{2})[-_.]?(\d{2})[-_.]?(\d{2})(?!\d)")
UNCLASSIFIED = "_未分类"
UNKNOWN_DATE = "_未识别日期"


@dataclass(frozen=True)
class FilePlan:
    """A single planned copy operation."""

    source: Path
    course: str
    date: dt.date | None
    destination_rel: Path

    @property
    def recognized(self) -> bool:
        return self.date is not None


def sanitize_component(value: str) -> str:
    """Remove characters that are unsafe in a path component."""
    value = value.strip().replace("/", "_").replace("\\", "_")
    for char in '<>:"|?*':
        value = value.replace(char, "_")
    return value or UNCLASSIFIED


def parse_metadata(filename: str) -> tuple[str, dt.date | None]:
    """Return ``(course, date)`` inferred from a file name.

    A file named ``数据结构_2026-12-26_第8章笔记.pdf`` yields
    ``("数据结构", date(2026, 12, 26))``.  If no valid date is found, the date
    is ``None``.
    """
    stem = Path(filename).stem
    course = stem.split("_", 1)[0].strip()
    course = sanitize_component(course) if course else UNCLASSIFIED

    date = None
    match = DATE_PATTERN.search(stem)
    if match:
        try:
            date = dt.date(
                int(match.group(1)),
                int(match.group(2)),
                int(match.group(3)),
            )
        except ValueError:
            date = None
    return course, date


def relative_target(course: str, date: dt.date | None, filename: str) -> Path:
    """Return the destination path relative to the output directory."""
    if date is not None:
        return Path(course) / date.isoformat() / filename
    return Path(UNCLASSIFIED) / UNKNOWN_DATE / filename


def plan_files(source: Path, destination: Path) -> list[FilePlan]:
    """Inspect all regular files under *source* without changing anything."""
    plans: list[FilePlan] = []
    for path in sorted(source.rglob("*")):
        if not path.is_file():
            continue
        course, date = parse_metadata(path.name)
        plans.append(
            FilePlan(
                source=path,
                course=course,
                date=date,
                destination_rel=relative_target(course, date, path.name),
            )
        )
    return plans


def unique_destination(path: Path) -> Path:
    """Return a non-existing path, adding `` (n)`` before the suffix if needed."""
    if not path.exists():
        return path
    stem = path.stem
    suffix = path.suffix
    n = 1
    while True:
        candidate = path.with_name(f"{stem} ({n}){suffix}")
        if not candidate.exists():
            return candidate
        n += 1


def validate_paths(source: Path, destination: Path) -> None:
    """Validate source and destination before planning/copying."""
    if not source.exists() or not source.is_dir():
        raise ValueError(f"源目录不存在或不是目录：{source}")
    source_resolved = source.resolve()
    destination_resolved = destination.resolve()
    if destination_resolved == source_resolved or source_resolved in destination_resolved.parents:
        raise ValueError("目标目录不能是源目录本身或其子目录。")


def organize(source: Path, destination: Path, dry_run: bool = False) -> list[Path]:
    """Copy all files according to their course/date metadata.

    Returns the actual destination paths.  When *dry_run* is true, no
    directories or files are created and planned paths are returned.
    """
    validate_paths(source, destination)
    plans = plan_files(source, destination)
    written: list[Path] = []
    for plan in plans:
        target = unique_destination(destination / plan.destination_rel)
        if dry_run:
            print(f"[dry-run] {plan.source} -> {target}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(plan.source, target)
            print(f"copied: {plan.source} -> {target}")
        written.append(target)
    return written


def command_scan(source: Path, destination: Path) -> int:
    """Print a non-destructive plan and return the number of files."""
    validate_paths(source, destination)
    plans = plan_files(source, destination)
    recognized = sum(plan.recognized for plan in plans)
    print(f"扫描到 {len(plans)} 个文件，其中 {recognized} 个识别出日期。")
    for plan in plans:
        state = "OK" if plan.recognized else "未识别日期"
        print(f"[{state}] {plan.source.relative_to(source)} -> {destination / plan.destination_rel}")
    return len(plans)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="按课程和日期整理课程资料（仅复制，不修改源文件）。",
    )
    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan = subparsers.add_parser("scan", help="只预览文件将被归档到哪里，不复制文件")
    scan.add_argument("source", type=Path, help="待扫描的源目录")
    scan.add_argument("--destination", type=Path, default=Path("organized"),
                      help="计划输出的目标目录（默认：organized）")

    organize_parser = subparsers.add_parser("organize", help="按课程和日期复制归档文件")
    organize_parser.add_argument("source", type=Path, help="待整理的源目录")
    organize_parser.add_argument("destination", type=Path, help="输出目录")
    organize_parser.add_argument("--dry-run", action="store_true",
                                 help="只显示计划，不实际复制")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "scan":
            command_scan(args.source, args.destination)
            return 0
        if args.command == "organize":
            written = organize(args.source, args.destination, dry_run=args.dry_run)
            action = "预览" if args.dry_run else "复制"
            print(f"完成{action}：共处理 {len(written)} 个文件。")
            return 0
    except ValueError as error:
        parser.error(str(error))
    except OSError as error:
        print(f"操作失败：{error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
