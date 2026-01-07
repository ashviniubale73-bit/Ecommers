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

@router.get("/", response_model=list[schemas.Favorite])
def read_favorites(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_from_token)
):
    favorites = crud.get_favorites(db, user_id=current_user.id)
    return favorites

@router.post("/", response_model=schemas.Favorite)
def add_to_favorites(
    favorite: schemas.FavoriteCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_from_token)
):
    # Check if product exists
    db_product = crud.get_product(db, product_id=favorite.product_id)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    
    added_favorite = crud.add_to_favorites(db, user_id=current_user.id, favorite=favorite)
    return added_favorite

@router.delete("/{favorite_id}", response_model=schemas.Favorite)
def remove_from_favorites(
    favorite_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user_from_token)
):
    # Check if favorite exists and belongs to user
    db_favorite = db.query(models.Favorite).filter(
        models.Favorite.id == favorite_id,
        models.Favorite.user_id == current_user.id
    ).first()
    
    if db_favorite is None:
        raise HTTPException(status_code=404, detail="Favorite not found")
    
    removed_favorite = crud.remove_from_favorites(db, favorite_id=favorite_id)
    return removed_favorite