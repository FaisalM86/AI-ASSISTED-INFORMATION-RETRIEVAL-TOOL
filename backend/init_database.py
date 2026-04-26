"""
Initialize database tables using SQLAlchemy models.
This creates all tables defined in the models and creates admin user.
Usage: python init_database.py
"""
import asyncio
from app.database import init_db, async_session_maker
from app.models.user import User
from app.services.auth import hash_password
from sqlalchemy import select

async def create_admin_user():
    """Create admin user if it doesn't exist."""
    async with async_session_maker() as session:
        # Check if admin user exists
        result = await session.execute(select(User).where(User.username == "admin"))
        existing_user = result.scalar_one_or_none()

        if existing_user:
            print("ℹ️  Admin user already exists")
            return

        # Create admin user
        admin_user = User(
            username="admin",
            email="admin@example.com",
            hashed_password=hash_password("admin123"),
            role="admin"
        )
        session.add(admin_user)
        await session.commit()
        print("✅ Admin user created successfully!")
        print("   Username: admin")
        print("   Password: admin123")

async def main():
    """Initialize all database tables and create admin user."""
    print("Initializing database...")

    # Create tables
    print("Creating tables...")
    await init_db()
    print("✅ Database tables created successfully!")

    # Create admin user
    print("\nCreating admin user...")
    await create_admin_user()

    print("\n✅ Database initialization complete!")
    print("\nTables:")
    print("  - users")
    print("  - documents")
    print("  - retrieval_units")

if __name__ == "__main__":
    asyncio.run(main())

