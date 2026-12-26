"""A stolen token kept working for up to 7 days after the password had been changed."""

from src.auth import get_password_hash


async def test_old_token_stops_working_after_a_password_change(admin_client, test_db_pool):
    old_hash = await test_db_pool.fetchval("SELECT hashed_password FROM users WHERE username = 'admin'")
    set_hash = "UPDATE users SET hashed_password = $1 WHERE username = 'admin'"
    assert (await admin_client.get("/auth/me")).status_code == 200
    try:
        await test_db_pool.execute(set_hash, get_password_hash("nowe_haslo"))
        assert (await admin_client.get("/auth/me")).status_code == 401
    finally:
        await test_db_pool.execute(set_hash, old_hash)
    assert (await admin_client.get("/auth/me")).status_code == 200
