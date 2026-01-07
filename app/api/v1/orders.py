from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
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

@router.post("/", response_model=schemas.Order)
def create_order(
    order: schemas.OrderCreate,
    order_items: List[schemas.OrderItemCreate],
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_from_token)
):
    # Validate order items and check stock
    total_amount = 0
    for item in order_items:
        db_product = crud.get_product(db, product_id=item.product_id)
        if db_product is None:
            raise HTTPException(status_code=404, detail=f"Product with id {item.product_id} not found")
        
        if db_product.stock_quantity < item.quantity:
            raise HTTPException(status_code=400, detail=f"Not enough items in stock for product {db_product.name}")
        
        # Set the price at the time of order
        item.price = db_product.price
        total_amount += db_product.price * item.quantity
    
    # Override total amount with calculated amount for security
    order_dict = order.dict()
    order_dict['total_amount'] = total_amount
    
    created_order = crud.create_order(
        db, 
        user_id=current_user.id, 
        order=schemas.OrderCreate(**order_dict), 
        order_items=order_items
    )
    
    # Update stock quantities
    for item in order_items:
        db_product = crud.get_product(db, product_id=item.product_id)
        db_product.stock_quantity -= item.quantity
        db.commit()
        db.refresh(db_product)
    
    return created_order

@router.get("/", response_model=list[schemas.Order])
def read_orders(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_from_token)
):
    if current_user.is_admin:
        # Admin can see all orders
        orders = db.query(models.Order).all()
    else:
        # Regular users can only see their own orders
        orders = crud.get_user_orders(db, user_id=current_user.id)
    return orders

@router.get("/{order_id}", response_model=schemas.Order)
def read_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_from_token)
):
    db_order = crud.get_order(db, order_id=order_id)
    if db_order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Check if user is authorized to view this order
    if not current_user.is_admin and db_order.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this order")
    
    return db_order

@router.put("/{order_id}/status", response_model=schemas.Order)
def update_order_status(
    order_id: int,
    status: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_from_token)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized to update order status")
    
    db_order = crud.get_order(db, order_id=order_id)
    if db_order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    
    updated_order = crud.update_order_status(db, order_id=order_id, status=status)
    return updated_order