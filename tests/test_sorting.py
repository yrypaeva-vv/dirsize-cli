import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from src.dirsize import main


class NameSortingTest(unittest.TestCase):
    def test_name_sort_keeps_human_sizes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, size in (("zeta", 2048), ("alpha", 1024)):
                child = root / name
                child.mkdir()
                (child / "file.bin").write_bytes(b"x" * size)
            output = StringIO()
            with redirect_stdout(output):
                code = main([str(root), "--human", "--sort", "name"])
            self.assertEqual(code, 0)
            self.assertEqual(output.getvalue(), "alpha\t1.0 KiB\nzeta\t2.0 KiB\n")


if __name__ == "__main__":
    unittest.main()
