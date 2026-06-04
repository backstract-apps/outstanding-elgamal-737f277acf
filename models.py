from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Categories(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    type = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class CollectionRecipes(Base):
    __tablename__ = "collection_recipes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    collection_id = Column(Integer)
    recipe_id = Column(Integer)
    sort_order = Column(Integer, nullable=True)
    added_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Collections(Base):
    __tablename__ = "collections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    description = Column(String, nullable=True)
    is_public = Column(Integer)
    cover_image_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Ingredients(Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer)
    name = Column(String)
    quantity = Column(String, nullable=True)
    unit = Column(String, nullable=True)
    sort_order = Column(Integer, nullable=True)


class RecipeCategories(Base):
    __tablename__ = "recipe_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer)
    category_id = Column(Integer)


class RecipeTags(Base):
    __tablename__ = "recipe_tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer)
    tag_id = Column(Integer)


class Recipes(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    category_id = Column(Integer, nullable=True)
    title = Column(String)
    description = Column(String, nullable=True)
    cook_time_minutes = Column(Integer, nullable=True)
    prep_time_minutes = Column(Integer, nullable=True)
    servings = Column(Integer, nullable=True)
    difficulty = Column(String, nullable=True)
    image_url = Column(String, nullable=True)
    is_featured = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Steps(Base):
    __tablename__ = "steps"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recipe_id = Column(Integer)
    step_number = Column(Integer)
    instruction = Column(String)
    image_url = Column(String, nullable=True)


class Tags(Base):
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    slug = Column(String)
    color_hex = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


