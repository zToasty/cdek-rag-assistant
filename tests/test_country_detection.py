from app.domain import detect_country


def test_detect_germany_ru() -> None:
    assert detect_country("Какие документы нужны для Германии?") == "germany"


def test_detect_france_ru() -> None:
    assert detect_country("Какие дедлайны во Франции?") == "france"


def test_detect_country_returns_none_when_country_is_missing() -> None:
    assert detect_country("Какие документы нужны для стажировки?") is None


def test_detect_country_returns_none_when_multiple_countries_are_present() -> None:
    assert detect_country("Сравни Германию и Францию") is None