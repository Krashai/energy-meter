
import asyncio
import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.auth import get_password_hash
from src.database.connection import get_pool
from src.database.repository import UserRepository

async def change_password(username, new_password):
    pool = await get_pool()
    try:
        user_repo = UserRepository(pool)
        user = await user_repo.get_user_by_username(username)
        if not user:
            print(f"❌ Error: User '{username}' not found.")
            return

        hashed_pw = get_password_hash(new_password)
        async with pool.acquire() as conn:
            await conn.execute(
                "UPDATE users SET hashed_password = $1 WHERE username = $2",
                hashed_pw, username
            )
        print(f"✅ Success: Password for user '{username}' has been changed.")
    finally:
        await pool.close()

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python scripts/change_password.py <username> <new_password>")
        sys.exit(1)
    
    username = sys.argv[1]
    new_password = sys.argv[2]
    asyncio.run(change_password(username, new_password))
