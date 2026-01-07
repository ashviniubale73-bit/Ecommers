from fastapi import APIRouter
from app.api.v1 import users, products, categories, cart, favorites, orders, auth, chatbot

router = APIRouter()

router.include_router(auth.router, tags=["auth"])
router.include_router(users.router, prefix="/users", tags=["users"])
router.include_router(categories.router, prefix="/categories", tags=["categories"])
router.include_router(products.router, prefix="/products", tags=["products"])
router.include_router(cart.router, prefix="/cart", tags=["cart"])
router.include_router(favorites.router, prefix="/favorites", tags=["favorites"])
router.include_router(orders.router, prefix="/orders", tags=["orders"])
router.include_router(chatbot.router, prefix="/chatbot", tags=["chatbot"])
