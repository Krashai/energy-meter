"""The README command for changing the admin password died with ModuleNotFoundError."""

from ._scripts import run_script


async def test_password_can_be_changed_and_changed_back(api_client, test_db_pool):
    async def login(password: str) -> int:
        r = await api_client.post("/auth/login", data={"username": "admin", "password": password})
        return r.status_code

    try:
        code, output = await run_script(
            test_db_pool, "scripts/change_password.py", "admin", "nowe_haslo")
        assert code == 0, output
        assert await login("nowe_haslo") == 200
        assert await login("admin123") == 401
    finally:
        await run_script(test_db_pool, "scripts/change_password.py", "admin", "admin123")
    assert await login("admin123") == 200
