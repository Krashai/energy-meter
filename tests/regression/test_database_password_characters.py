"""A strong password with characters such as @ or / broke the database address."""

from urllib.parse import unquote, urlsplit

from src.config import DatabaseSettings


def test_any_password_survives_in_the_dsn():
    password = "p@ss/w:rd#1?%&+ ł"
    dsn = urlsplit(DatabaseSettings(
        host="db", port=5432, user="energy", password=password, name="em").dsn)
    assert (dsn.hostname, dsn.port, dsn.path) == ("db", 5432, "/em")
    assert unquote(dsn.password) == password
