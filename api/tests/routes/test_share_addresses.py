"""s50: the site is told where an address can be typed (D-163)."""


def test_addresses_are_accepted_only_where_google_proves_them(make_client) -> None:
    google = {"google_client_id": "a", "google_client_secret": "b"}
    told = {
        mode: make_client(auth_mode=mode, **google).get("/api/instance").json()["share_by_address"]
        for mode in ("google", "mock", "password", "off")
    }
    assert told == {"google": True, "mock": True, "password": False, "off": False}
