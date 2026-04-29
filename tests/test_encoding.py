from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
TEXT_FILE_GLOBS = (
    "app/**/*.py",
    "tests/**/*.py",
    "data/**/*.txt",
    "*.md",
    "*.toml",
    "*.yml",
    "*.yaml",
    ".env.example",
)


def iter_project_text_files() -> list[Path]:
    files: set[Path] = set()
    for pattern in TEXT_FILE_GLOBS:
        files.update(ROOT.glob(pattern))
    return sorted(path for path in files if path.is_file())


def test_project_text_files_are_utf8() -> None:
    failed_files: list[str] = []

    for path in iter_project_text_files():
        try:
            path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            failed_files.append(str(path.relative_to(ROOT)))

    assert not failed_files, f"Non-UTF8 files found: {failed_files}"
