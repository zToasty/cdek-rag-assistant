from pathlib import Path

from app.rag.loader import infer_country_from_filename, load_text_documents


def test_infer_country_from_filename() -> None:
    assert infer_country_from_filename("germany_rules.txt") == "germany"
    assert infer_country_from_filename("france_rules.txt") == "france"
    assert infer_country_from_filename("general_info.txt") is None


def test_load_text_documents() -> None:
    documents = load_text_documents(Path("data"))

    assert len(documents) == 5
    assert {document.filename for document in documents} == {
        "benefits.txt",
        "deadlines.txt",
        "france_rules.txt",
        "general_info.txt",
        "germany_rules.txt",
    }