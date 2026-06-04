from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Categories(BaseModel):
    name: str
    type: str
    created_at_dt: Optional[Any]=None


class ReadCategories(BaseModel):
    name: str
    type: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CollectionRecipes(BaseModel):
    collection_id: int
    recipe_id: int
    sort_order: Optional[Union[int, float]]=None
    added_at_dt: Optional[Any]=None


class ReadCollectionRecipes(BaseModel):
    collection_id: int
    recipe_id: int
    sort_order: Optional[Union[int, float]]=None
    added_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Collections(BaseModel):
    user_id: int
    title: str
    description: Optional[str]=None
    is_public: int
    cover_image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCollections(BaseModel):
    user_id: int
    title: str
    description: Optional[str]=None
    is_public: int
    cover_image_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Ingredients(BaseModel):
    recipe_id: int
    name: str
    quantity: Optional[str]=None
    unit: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None


class ReadIngredients(BaseModel):
    recipe_id: int
    name: str
    quantity: Optional[str]=None
    unit: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class RecipeCategories(BaseModel):
    recipe_id: int
    category_id: int


class ReadRecipeCategories(BaseModel):
    recipe_id: int
    category_id: int
    class Config:
        from_attributes = True


class RecipeTags(BaseModel):
    recipe_id: int
    tag_id: int


class ReadRecipeTags(BaseModel):
    recipe_id: int
    tag_id: int
    class Config:
        from_attributes = True


class Recipes(BaseModel):
    user_id: int
    category_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    cook_time_minutes: Optional[Union[int, float]]=None
    prep_time_minutes: Optional[Union[int, float]]=None
    servings: Optional[Union[int, float]]=None
    difficulty: Optional[str]=None
    image_url: Optional[str]=None
    is_featured: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadRecipes(BaseModel):
    user_id: int
    category_id: Optional[Union[int, float]]=None
    title: str
    description: Optional[str]=None
    cook_time_minutes: Optional[Union[int, float]]=None
    prep_time_minutes: Optional[Union[int, float]]=None
    servings: Optional[Union[int, float]]=None
    difficulty: Optional[str]=None
    image_url: Optional[str]=None
    is_featured: int
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Steps(BaseModel):
    recipe_id: int
    step_number: int
    instruction: str
    image_url: Optional[str]=None


class ReadSteps(BaseModel):
    recipe_id: int
    step_number: int
    instruction: str
    image_url: Optional[str]=None
    class Config:
        from_attributes = True


class Tags(BaseModel):
    name: str
    slug: str
    color_hex: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadTags(BaseModel):
    name: str
    slug: str
    color_hex: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostTags(BaseModel):
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    color_hex: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=100)
    color_hex: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSteps(BaseModel):
    recipe_id: Union[int, float] = Field(...)
    step_number: Union[int, float] = Field(...)
    instruction: str = Field(..., max_length=100)
    image_url: Optional[str]=None

    class Config:
        from_attributes = True



class PutStepsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipe_id: Union[int, float] = Field(...)
    step_number: Union[int, float] = Field(...)
    instruction: str = Field(..., max_length=100)
    image_url: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecipeTags(BaseModel):
    recipe_id: Union[int, float] = Field(...)
    tag_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutRecipeTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipe_id: Union[int, float] = Field(...)
    tag_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostRecipes(BaseModel):
    user_id: Union[int, float] = Field(...)
    category_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    cook_time_minutes: Optional[Union[int, float]]=None
    prep_time_minutes: Optional[Union[int, float]]=None
    servings: Optional[Union[int, float]]=None
    difficulty: Optional[str]=None
    image_url: Optional[str]=None
    is_featured: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRecipesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    category_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    cook_time_minutes: Optional[Union[int, float]]=None
    prep_time_minutes: Optional[Union[int, float]]=None
    servings: Optional[Union[int, float]]=None
    difficulty: Optional[str]=None
    image_url: Optional[str]=None
    is_featured: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostIngredients(BaseModel):
    recipe_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    quantity: Optional[str]=None
    unit: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PutIngredientsId(BaseModel):
    id: str = Field(..., max_length=100)
    recipe_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=150)
    quantity: Optional[str]=None
    unit: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None

    class Config:
        from_attributes = True



class PostCollections(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    is_public: Union[int, float] = Field(...)
    cover_image_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCollectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    description: Optional[str]=None
    is_public: Union[int, float] = Field(...)
    cover_image_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategories(BaseModel):
    name: str = Field(..., max_length=100)
    type: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    type: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCollectionRecipes(BaseModel):
    collection_id: Union[int, float] = Field(...)
    recipe_id: Union[int, float] = Field(...)
    sort_order: Optional[Union[int, float]]=None
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCollectionRecipesId(BaseModel):
    id: str = Field(..., max_length=100)
    collection_id: Union[int, float] = Field(...)
    recipe_id: Union[int, float] = Field(...)
    sort_order: Optional[Union[int, float]]=None
    added_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostRecipeCategories(BaseModel):
    recipe_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutRecipeCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    recipe_id: Union[int, float] = Field(...)
    category_id: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStepsIdQueryParams(BaseModel):
    """Query parameter validation for get_steps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStepsIdQueryParams(BaseModel):
    """Query parameter validation for delete_steps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecipeTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_recipe_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecipesIdQueryParams(BaseModel):
    """Query parameter validation for get_recipes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecipesIdQueryParams(BaseModel):
    """Query parameter validation for delete_recipes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRecipeCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_recipe_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetIngredientsIdQueryParams(BaseModel):
    """Query parameter validation for get_ingredients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteIngredientsIdQueryParams(BaseModel):
    """Query parameter validation for delete_ingredients_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCollectionRecipesIdQueryParams(BaseModel):
    """Query parameter validation for get_collection_recipes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCollectionRecipesIdQueryParams(BaseModel):
    """Query parameter validation for delete_collection_recipes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecipeTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_recipe_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRecipeCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_recipe_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
