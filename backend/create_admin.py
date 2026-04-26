"""
Script to create an admin user in the database.
Usage: python create_admin.py
"""
import asyncio
import sys
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import async_session_maker, init_db
from app.models.user import User, UserRole
from app.services.auth import hash_password

async def create_admin_user():
    """Create an admin user in the database."""
    # Initialize database
    await init_db()
    
    # Get user input
    username = input("Enter admin username (default: admin): ").strip() or "admin"
    email = input("Enter admin email (default: admin@example.com): ").strip() or "admin@example.com"
    password = input("Enter admin password (default: admin123): ").strip() or "admin123"
    
    # Hash the password
    hashed_password = hash_password(password)
    
    # Create user
    async with async_session_maker() as session:
        # Check if user already exists
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.username == username))
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            print(f"\n❌ User '{username}' already exists!")
            update = input("Do you want to update the password? (y/n): ").strip().lower()
            if update == 'y':
                existing_user.hashed_password = hashed_password
                existing_user.role = UserRole.ADMIN
                await session.commit()
                print(f"\n✅ Admin user '{username}' updated successfully!")
                print(f"   Email: {existing_user.email}")
                print(f"   Role: {existing_user.role.value}")
            else:
                print("Operation cancelled.")
            return
        
        # Create new user
        admin_user = User(
            username=username,
            email=email,
            hashed_password=hashed_password,
            role=UserRole.ADMIN
        )
        
        session.add(admin_user)
        await session.commit()
        await session.refresh(admin_user)
        
        print(f"\n✅ Admin user created successfully!")
        print(f"   Username: {admin_user.username}")
        print(f"   Email: {admin_user.email}")
        print(f"   Role: {admin_user.role.value}")
        print(f"   ID: {admin_user.id}")
        print(f"\nYou can now login with:")
        print(f"   Username: {username}")
        print(f"   Password: {password}")

if __name__ == "__main__":
    try:
        asyncio.run(create_admin_user())
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

