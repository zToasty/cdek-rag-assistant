from typing import Literal

Country = Literal["germany", "france"]


COUNTRY_ALIASES: dict[Country, tuple[str, ...]] = {
    "germany": (
        "germany",
        "deutschland",
        "германия",
        "германии",
        "германию",
        "немецкая",
        "немецкий",
    ),
    "france": (
        "france",
        "франция",
        "франции",
        "францию",
        "французская",
        "французский",
    ),
}


COUNTRY_DISPLAY_NAMES: dict[Country, str] = {
    "germany": "Германия",
    "france": "Франция",
}


def detect_country(text: str) -> Country | None:
    normalized_text = text.lower()

    matched_countries: list[Country] = []

    for country, aliases in COUNTRY_ALIASES.items():
        if any(alias in normalized_text for alias in aliases):
            matched_countries.append(country)

    if len(matched_countries) == 1:
        return matched_countries[0]
    
    return None


def get_country_display_name(country: Country) -> str:
    return COUNTRY_DISPLAY_NAMES[country]