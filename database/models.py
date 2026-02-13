from datetime import datetime

from sqlalchemy import BigInteger, String, ForeignKey, Text, Float, DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from typing import Optional


class Base(DeclarativeBase):
	pass


class Admin(Base):
	__tablename__ = 'admins'

	id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
	user_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
	username: Mapped[Optional[str]] = mapped_column(String(100))
	added_by: Mapped[Optional[int]] = mapped_column(BigInteger)
	created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Category(Base):
	__tablename__ = 'categories'

	id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
	name: Mapped[str] = mapped_column(String(100), nullable=False)
	parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey('categories.id', ondelete='CASCADE'))

	products: Mapped[list["Product"]] = relationship(back_populates="category")
	leads: Mapped[list["Lead"]] = relationship(back_populates="category")


class Product(Base):
	__tablename__ = 'products'

	id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
	name: Mapped[str] = mapped_column(String(200))
	description: Mapped[Optional[str]] = mapped_column(Text)
	price: Mapped[Optional[float]] = mapped_column(Float)
	country: Mapped[Optional[str]] = mapped_column(String(100))
	size: Mapped[Optional[str]] = mapped_column(String(100))
	product_type: Mapped[Optional[str]] = mapped_column(String(100))
	images: Mapped[str] = mapped_column(Text)

	category_id: Mapped[int] = mapped_column(ForeignKey('categories.id', ondelete='CASCADE'))
	category: Mapped["Category"] = relationship(back_populates="products")


class Lead(Base):
	__tablename__ = 'leads'

	id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
	user_id: Mapped[Optional[int]] = mapped_column(BigInteger)
	client_name: Mapped[Optional[str]] = mapped_column(String(100))
	client_phone: Mapped[Optional[str]] = mapped_column(String(20))

	product_id: Mapped[Optional[int]] = mapped_column(ForeignKey('products.id'))
	category_id: Mapped[Optional[int]] = mapped_column(ForeignKey('categories.id'))
	
	comment: Mapped[Optional[str]] = mapped_column(Text)
	product: Mapped[Optional["Product"]] = relationship("Product", lazy="selectin")
	category: Mapped[Optional["Category"]] = relationship(back_populates="leads", lazy="selectin")
	status: Mapped[str] = mapped_column(String(20), default="new")
	created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())