"""
Simple script to create an admin user with default credentials.
Usage: python create_admin_simple.py
"""
import asyncio
from app.database import async_session_maker, init_db
from app.models.user import User, UserRole
from app.services.auth import hash_password
from sqlalchemy import select

async def create_admin_user():
    """Create an admin user with default credentials."""
    # Initialize database
    await init_db()
    
    # Default credentials
    username = "admin"
    email = "admin@example.com"
    password = "admin123"
    
    # Hash the password
    hashed_password = hash_password(password)
    
    # Create user
    async with async_session_maker() as session:
        # Check if user already exists
        result = await session.execute(select(User).where(User.username == username))
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            print(f"User '{username}' already exists. Updating password and role...")
            existing_user.hashed_password = hashed_password
            existing_user.role = UserRole.ADMIN
            existing_user.email = email
            await session.commit()
            print(f"\n✅ Admin user '{username}' updated successfully!")
        else:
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
            print(f"   ID: {admin_user.id}")
        
        print(f"\n📝 Login credentials:")
        print(f"   Username: {username}")
        print(f"   Password: {password}")
        print(f"   Email: {email}")
        print(f"   Role: admin")

if __name__ == "__main__":
    asyncio.run(create_admin_user())

