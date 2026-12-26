"""Tests for the course materials organizer."""

from __future__ import annotations

import tempfile
import unittest
from datetime import date
from pathlib import Path

import organizer


class TestParseMetadata(unittest.TestCase):
    def test_date_with_hyphens(self) -> None:
        course, parsed = organizer.parse_metadata("数据结构_2026-12-26_第8章笔记.pdf")
        self.assertEqual(course, "数据结构")
        self.assertEqual(parsed, date(2026, 12, 26))

    def test_compact_date(self) -> None:
        course, parsed = organizer.parse_metadata("英语_20261225_听力.mp3")
        self.assertEqual(course, "英语")
        self.assertEqual(parsed, date(2026, 12, 25))

    def test_invalid_date(self) -> None:
        _, parsed = organizer.parse_metadata("操作系统_2026-13-40_错误日期.txt")
        self.assertIsNone(parsed)

    def test_missing_material_part(self) -> None:
        course, parsed = organizer.parse_metadata("待整理资料.pdf")
        self.assertEqual(course, "待整理资料")
        self.assertIsNone(parsed)


class TestOrganize(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "raw"
        self.destination = self.root / "organized"
        self.source.mkdir()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_course_and_date_directory(self) -> None:
        (self.source / "数据结构_2026-12-26_第8章笔记.txt").write_text("test", encoding="utf-8")
        written = organizer.organize(self.source, self.destination)
        target = self.destination / "数据结构" / "2026-12-26" / "数据结构_2026-12-26_第8章笔记.txt"
        self.assertEqual(written, [target])
        self.assertTrue(target.exists())

    def test_unrecognised_file_is_preserved(self) -> None:
        (self.source / "待整理资料.txt").write_text("keep me", encoding="utf-8")
        organizer.organize(self.source, self.destination)
        target = self.destination / "_未分类" / "_未识别日期" / "待整理资料.txt"
        self.assertTrue(target.exists())

    def test_duplicate_names_are_not_overwritten(self) -> None:
        (self.source / "数据结构_2026-12-26_笔记.txt").write_text("first", encoding="utf-8")
        organizer.organize(self.source, self.destination)
        (self.source / "数据结构_2026-12-26_笔记.txt").write_text("second", encoding="utf-8")
        written = organizer.organize(self.source, self.destination)
        self.assertEqual(written[0].name, "数据结构_2026-12-26_笔记 (1).txt")
        self.assertTrue(written[0].exists())

    def test_dry_run_does_not_create_files(self) -> None:
        (self.source / "数据结构_2026-12-26_第8章笔记.txt").write_text("test", encoding="utf-8")
        written = organizer.organize(self.source, self.destination, dry_run=True)
        self.assertFalse(written[0].exists())
        self.assertFalse(self.destination.exists())

    def test_destination_inside_source_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            organizer.organize(self.source, self.source / "organized")


if __name__ == "__main__":
    unittest.main()
