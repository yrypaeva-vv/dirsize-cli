import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from src.dirsize import main


class MainTest(unittest.TestCase):
    def test_human_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            large = root / "large"
            large.mkdir()
            (large / "payload.bin").write_bytes(b"a" * 2048)
            small = root / "small"
            small.mkdir()
            (small / "payload.bin").write_bytes(b"b" * 1024)
            output = StringIO()
            with redirect_stdout(output):
                code = main([str(root), "--human"])
            self.assertEqual(code, 0)
            self.assertEqual(output.getvalue(), "large\t2.0 KiB\nsmall\t1.0 KiB\n")

    def test_name_sort(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, size in (("zeta", 4), ("alpha", 1)):
                child = root / name
                child.mkdir()
                (child / "file.bin").write_bytes(b"x" * size)
            output = StringIO()
            with redirect_stdout(output):
                code = main([str(root), "--sort", "name"])
            self.assertEqual(code, 0)
            self.assertEqual(output.getvalue(), "alpha\t1\nzeta\t4\n")

    def test_missing_path_returns_two(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing"
            error = StringIO()
            with redirect_stderr(error):
                code = main([str(missing)])
            self.assertEqual(code, 2)
            self.assertIn("no such path", error.getvalue())


if __name__ == "__main__":
    unittest.main()
