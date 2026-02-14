"""
MODELOS ORM - BASE DE DATOS SAKILA
SQLAlchemy ORM models para las 15 tablas del esquema Sakila.
"""

from sqlalchemy import Column, Integer, SmallInteger, String, TIMESTAMP, Numeric, Text, DateTime
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Actor(Base):
    __tablename__ = 'actor'
    
    actor_id = Column(SmallInteger, primary_key=True)
    first_name = Column(String(45), nullable=False)
    last_name = Column(String(45), nullable=False)
    last_update = Column(TIMESTAMP, nullable=False)


class Country(Base):
    __tablename__ = 'country'
    
    country_id = Column(SmallInteger, primary_key=True)
    country = Column(String(50), nullable=False)
    last_update = Column(TIMESTAMP, nullable=False)


class City(Base):
    __tablename__ = 'city'
    
    city_id = Column(SmallInteger, primary_key=True)
    city = Column(String(50), nullable=False)
    country_id = Column(SmallInteger, nullable=False)
    last_update = Column(TIMESTAMP, nullable=False)


class Address(Base):
    __tablename__ = 'address'
    
    address_id = Column(SmallInteger, primary_key=True)
    address = Column(String(50), nullable=False)
    address2 = Column(String(50))
    district = Column(String(20), nullable=False)
    city_id = Column(SmallInteger, nullable=False)
    postal_code = Column(String(10))
    phone = Column(String(20), nullable=False)
    last_update = Column(TIMESTAMP, nullable=False)


class Category(Base):
    __tablename__ = 'category'
    
    category_id = Column(SmallInteger, primary_key=True)
    name = Column(String(25), nullable=False)
    last_update = Column(TIMESTAMP, nullable=False)


class Language(Base):
    __tablename__ = 'language'
    
    language_id = Column(SmallInteger, primary_key=True)
    name = Column(String(20), nullable=False)
    last_update = Column(TIMESTAMP, nullable=False)


class Film(Base):
    __tablename__ = 'film'
    
    film_id = Column(SmallInteger, primary_key=True)
    title = Column(String(128), nullable=False)
    description = Column(Text)
    release_year = Column(SmallInteger)
    language_id = Column(SmallInteger, nullable=False)
    original_language_id = Column(SmallInteger)
    rental_duration = Column(SmallInteger, nullable=False)
    rental_rate = Column(Numeric(4, 2), nullable=False)
    length = Column(SmallInteger)
    replacement_cost = Column(Numeric(5, 2), nullable=False)
    rating = Column(String(10))
    special_features = Column(String(255))
    last_update = Column(TIMESTAMP, nullable=False)


class FilmCategory(Base):
    __tablename__ = 'film_category'
    
    film_id = Column(SmallInteger, primary_key=True)
    category_id = Column(SmallInteger, primary_key=True)
    last_update = Column(TIMESTAMP, nullable=False)


class Store(Base):
    __tablename__ = 'store'
    
    store_id = Column(SmallInteger, primary_key=True)
    manager_staff_id = Column(SmallInteger)
    address_id = Column(SmallInteger, nullable=False)
    last_update = Column(TIMESTAMP, nullable=False)


class Staff(Base):
    __tablename__ = 'staff'
    
    staff_id = Column(SmallInteger, primary_key=True)
    first_name = Column(String(45), nullable=False)
    last_name = Column(String(45), nullable=False)
    address_id = Column(SmallInteger, nullable=False)
    email = Column(String(50))
    store_id = Column(SmallInteger, nullable=False)
    active = Column(SmallInteger, nullable=False)
    username = Column(String(16), nullable=False)
    contrasena = Column(String(40))
    last_update = Column(TIMESTAMP, nullable=False)


class Customer(Base):
    __tablename__ = 'customer'
    
    customer_id = Column(SmallInteger, primary_key=True)
    store_id = Column(SmallInteger, nullable=False)
    first_name = Column(String(45), nullable=False)
    last_name = Column(String(45), nullable=False)
    email = Column(String(50))
    address_id = Column(SmallInteger, nullable=False)
    active = Column(SmallInteger, nullable=False)
    create_date = Column(DateTime, nullable=False)
    last_update = Column(TIMESTAMP, nullable=False)


class Inventory(Base):
    __tablename__ = 'inventory'
    
    inventory_id = Column(Integer, primary_key=True)
    film_id = Column(SmallInteger, nullable=False)
    store_id = Column(SmallInteger, nullable=False)
    last_update = Column(TIMESTAMP, nullable=False)


class Rental(Base):
    __tablename__ = 'rental'
    
    rental_id = Column(Integer, primary_key=True)
    rental_date = Column(DateTime, nullable=False)
    inventory_id = Column(Integer, nullable=False)
    customer_id = Column(SmallInteger, nullable=False)
    return_date = Column(DateTime)
    staff_id = Column(SmallInteger, nullable=False)
    last_update = Column(TIMESTAMP, nullable=False)


class Payment(Base):
    __tablename__ = 'payment'
    
    payment_id = Column(SmallInteger, primary_key=True)
    customer_id = Column(SmallInteger, nullable=False)
    staff_id = Column(SmallInteger, nullable=False)
    rental_id = Column(Integer, nullable=False)
    amount = Column(Numeric(5, 2), nullable=False)
    payment_date = Column(DateTime, nullable=False)
    last_update = Column(TIMESTAMP, nullable=False)