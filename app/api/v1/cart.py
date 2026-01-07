from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import schemas, crud, models
from app.db.session import get_db
# We'll define the dependency locally to avoid circular imports
from fastapi.security import OAuth2PasswordBearer
from app.core.security import get_current_user

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")

def get_current_user_from_token(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    user = get_current_user(db, token)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

router = APIRouter()

@router.get("/", response_model=list[schemas.CartItem])
def read_cart_items(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_from_token)
):
    cart_items = crud.get_cart_items(db, user_id=current_user.id)
    return cart_items

@router.post("/", response_model=schemas.CartItem)
def add_to_cart(
    cart_item: schemas.CartItemCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_from_token)
):
    # Check if product exists
    db_product = crud.get_product(db, product_id=cart_item.product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Check if product is in stock
    if db_product.stock_quantity < cart_item.quantity:
        raise HTTPException(status_code=400, detail="Not enough items in stock")
    
    added_item = crud.add_to_cart(db, user_id=current_user.id, cart_item=cart_item)
    return added_item

@router.put("/{cart_item_id}", response_model=schemas.CartItem)
def update_cart_item(
    cart_item_id: int,
    quantity: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_from_token)
):
    # Check if cart item exists and belongs to user
    db_cart_item = db.query(models.CartItem).filter(
        models.CartItem.id == cart_item_id,
        models.CartItem.user_id == current_user.id
    ).first()
    
    if db_cart_item is None:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    # Check if product is in stock
    db_product = crud.get_product(db, product_id=db_cart_item.product_id)
    if db_product.stock_quantity < quantity:
        raise HTTPException(status_code=400, detail="Not enough items in stock")
    
    updated_item = crud.update_cart_item(db, cart_item_id=cart_item_id, quantity=quantity)
    return updated_item

@router.delete("/{cart_item_id}", response_model=schemas.CartItem)
def remove_from_cart(
    cart_item_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_from_token)
):
    # Check if cart item exists and belongs to user
    db_cart_item = db.query(models.CartItem).filter(
        models.CartItem.id == cart_item_id,
        models.CartItem.user_id == current_user.id
    ).first()
    
    if db_cart_item is None:
        raise HTTPException(status_code=404, detail="Cart item not found")
    
    removed_item = crud.remove_from_cart(db, cart_item_id=cart_item_id)
    return removed_item