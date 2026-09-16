# dirsize-cli

`dirsize-cli` prints the total size of every immediate child directory. It is a small stdlib-only Python utility for quick disk usage checks without walking the whole tree by hand.

## Behavior

- Accepts a directory path; defaults to `.`.
- Reports only immediate child directories, not files.
- Sums regular files recursively inside each child.
- Skips symlinks to avoid loops and double counting.
- Sorts by size descending by default.
- `--human` switches byte counts to KiB, MiB, and GiB.
- `--sort name` switches to alphabetical output.
- Unreadable files and directories are ignored.
- Exits with status 2 when the target is missing or not a directory.

## Usage

```console
$ python src/dirsize.py . --human
src	48.2 KiB
tests	12.0 KiB
docs	3.5 KiB
```

Plain bytes:

```console
$ python src/dirsize.py /srv/data
cache	20480
logs	1024
```

## Caveats

Sizes come from `stat()` and are not allocated block counts. Sparse files, hard links, and files changed during a scan can make the totals differ from tools such as `du`. Symlinked directories are intentionally skipped.

## Tests

```console
python -m unittest discover -s tests
```
