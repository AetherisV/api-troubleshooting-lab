from src.lab.status_info import get_status_info


def test_get_status_info_for_known_code() -> None:
    assert get_status_info(200) == "OK: The request succeeded."


def test_get_status_info_for_not_found() -> None:
    assert get_status_info(404) == (
        "Not Found: The requested resource does not exist at this address."
    )


def test_get_status_info_for_unknown_code() -> None:
    assert get_status_info(999) == "Unknown HTTP status code."