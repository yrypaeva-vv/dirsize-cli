import tempfile
import unittest
from pathlib import Path

from src.dirsize import child_directory_sizes, directory_size, human_size


class HumanSizeTest(unittest.TestCase):
    def test_zero_bytes(self) -> None:
        self.assertEqual(human_size(0), "0 B")

    def test_small_bytes(self) -> None:
        self.assertEqual(human_size(1023), "1023 B")

    def test_kibibytes(self) -> None:
        self.assertEqual(human_size(1024), "1.0 KiB")

    def test_mebibytes(self) -> None:
        self.assertEqual(human_size(1536 * 1024), "1.5 MiB")


class DirectorySizeTest(unittest.TestCase):
    def test_nested_files_are_summed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "one.txt").write_bytes(b"a" * 10)
            nested = root / "nested"
            nested.mkdir()
            (nested / "two.txt").write_bytes(b"b" * 15)
            self.assertEqual(directory_size(root), 25)

    def test_missing_directory_is_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing"
            self.assertEqual(directory_size(missing), 0)


class ChildDirectorySizesTest(unittest.TestCase):
    def test_only_child_directories_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "loose.txt").write_bytes(b"x" * 40)
            alpha = root / "alpha"
            alpha.mkdir()
            (alpha / "data.bin").write_bytes(b"a" * 30)
            beta = root / "beta"
            beta.mkdir()
            (beta / "data.bin").write_bytes(b"b" * 10)
            rows = child_directory_sizes(root)
            self.assertEqual([name for name, _ in rows], ["alpha", "beta"])
            self.assertEqual(rows[0][1], 30)
            self.assertEqual(rows[1][1], 10)

    def test_name_ties_break_alphabetically(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("zeta", "alpha"):
                child = root / name
                child.mkdir()
                (child / "same.bin").write_bytes(b"z")
            rows = child_directory_sizes(root)
            self.assertEqual([name for name, _ in rows], ["alpha", "zeta"])


if __name__ == "__main__":
    unittest.main()
