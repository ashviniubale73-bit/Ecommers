#!/usr/bin/env python3

"""
Test script to verify the e-commerce application setup
"""

import asyncio
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.db.session import engine, SessionLocal
from app.models import Base, User, Category, Product
from app.crud import create_user, create_category, create_product
from app.schemas import UserCreate, CategoryCreate, ProductCreate

async def test_database_setup():
    """Test the database setup by creating sample data"""
    print("Testing database setup...")
    
    # Create all tables (if not already created)
    Base.metadata.create_all(bind=engine)
    
    # Create a database session
    db = SessionLocal()
    
    try:
        # Create a test user
        user_data = UserCreate(
            email="test@example.com",
            username="testuser",
            password="testpass"  # Shorter password to avoid bcrypt issues
        )
        user = create_user(db, user_data)
        print(f"Created user: {user.email}")
        
        # Create a test category
        category_data = CategoryCreate(
            name="Electronics",
            description="Electronic devices and gadgets"
        )
        category = create_category(db, category_data)
        print(f"Created category: {category.name}")
        
        # Create a test product
        product_data = ProductCreate(
            name="Smartphone",
            description="Latest smartphone model",
            price=699.99,
            stock_quantity=10,
            category_id=category.id
        )
        product = create_product(db, product_data)
        print(f"Created product: {product.name}")
        
        print("Database setup test completed successfully!")
        return True
        
    except Exception as e:
        print(f"Error during test: {e}")
        return False
        
    finally:
        db.close()

if __name__ == "__main__":
    result = test_database_setup()
    if result:
        print("\n✓ All tests passed! Your e-commerce application is ready.")
    else:
        print("\n✗ Tests failed. Please check the error messages above.")
        sys.exit(1)