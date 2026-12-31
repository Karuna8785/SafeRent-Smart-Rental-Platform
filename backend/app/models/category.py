from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(80), unique=True, nullable=False)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    description = Column(String(255), nullable=True)
    icon = Column(String(60), default="package", nullable=False)
    image_url = Column(String(500), nullable=True)

    products = relationship("Product", back_populates="category")
