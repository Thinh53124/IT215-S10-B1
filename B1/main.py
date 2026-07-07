from fastapi import FastAPI, Depends, status
from sqlalchemy.orm import Session

from .database import *
from .models import *
from .schema import *
from .user_service import *

app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.post("/products", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def add_product(product: ProductCreate, db: Session = Depends(get_db)):
    return create_product(product, db)

"""
Lỗi 1: Thiếu lệnh xác thực lưu dữ liệu (db.commit())
Hành vi lỗi trong code hiện tại: Sau khi gọi db.add(new_product), chương trình trả về kết quả ngay mà không gọi db.commit().
Hậu quả đối với Database MySQL: Dữ liệu chỉ được thêm vào Session của SQLAlchemy, không được ghi vĩnh viễn xuống bảng products. Khi kiểm tra MySQL, bảng vẫn không có bản ghi nào.
Cách khắc phục bằng SQLAlchemy: Sau db.add(new_product) cần gọi db.commit() để xác nhận transaction và nên gọi thêm db.refresh(new_product) để cập nhật lại dữ liệu của đối tượng.

Lỗi 2: Không giải phóng/đóng Session
Hành vi lỗi trong code hiện tại: Mở Session bằng SessionLocal() nhưng không gọi db.close() sau khi hoàn thành xử lý.
Hậu quả đối với Database MySQL: Kết nối đến MySQL không được giải phóng, nếu có nhiều request liên tiếp sẽ làm tăng số lượng kết nối đang mở, có thể làm đầy connection pool và ảnh hưởng hiệu năng hệ thống.
Cách khắc phục bằng SQLAlchemy: Đóng Session bằng db.close() hoặc sử dụng Depends(get_db) với yield để Session được đóng tự động sau khi request kết thúc.
"""