from sqlalchemy.orm import Session
from .models import ProductModel
from .schema import ProductCreate

def create_product(product: ProductCreate, db: Session):

    new_product = ProductModel(
        sku=product.sku,
        name=product.name,
        price=product.price
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product