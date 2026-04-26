from dataclasses import dataclass
from pathlib import Path

from app.domain import Country


@dataclass(frozen=True)
class TextDocument:
    filename: str
    path: Path
    content: str
    country: Country | None = None


def infer_country_from_filename(filename: str) -> Country | None:
    normalized_filename = filename.lower()

    if "germany" in normalized_filename:
        return "germany"

    if "france" in normalized_filename:
        return "france"
    
    return None


def load_text_documents(data_dir: Path) -> list[TextDocument]:
    if not data_dir.exists():
        raise FileNotFoundError(f"Data directory does not exists: {data_dir}")
    
    documents: list[TextDocument] = []

    for file_path in sorted(data_dir.glob("*.txt")):
        content = file_path.read_text(encoding="utf-8").strip()

        if not content:
            continue

        documents.append(
            TextDocument(
                filename=file_path.name,
                path=file_path,
                content=content,
                country=infer_country_from_filename(file_path.name),
            )
        )

    return documents