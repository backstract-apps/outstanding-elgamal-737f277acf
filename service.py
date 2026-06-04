from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.Tags)

    tags_all = query.all()
    tags_all = [new_data.to_dict() for new_data in tags_all] if tags_all else tags_all

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tags_all": tags_all},
    }
    return res


async def get_collection_recipes(
    request: Request,
    db: Session,
):

    query = db.query(models.CollectionRecipes)

    collection_recipes_all = query.all()
    collection_recipes_all = (
        [new_data.to_dict() for new_data in collection_recipes_all]
        if collection_recipes_all
        else collection_recipes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_recipes_all": collection_recipes_all},
    }
    return res


async def get_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tags)
    query = query.filter(and_(models.Tags.id == id))

    tags_one = query.first()

    tags_one = (
        (tags_one.to_dict() if hasattr(tags_one, "to_dict") else vars(tags_one))
        if tags_one
        else tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tags_one": tags_one},
    }
    return res


async def post_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostTags,
):
    name: str = raw_data.name
    slug: str = raw_data.slug
    color_hex: str = raw_data.color_hex
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "slug": slug,
        "color_hex": color_hex,
        "created_at_dt": created_at_dt,
    }
    new_tags = models.Tags(**record_to_be_added)
    db.add(new_tags)
    db.commit()
    db.refresh(new_tags)
    tags_inserted_record = new_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tags_inserted_record": tags_inserted_record},
    }
    return res


async def put_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTagsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    slug: str = raw_data.slug
    color_hex: str = raw_data.color_hex
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Tags)
    query = query.filter(and_(models.Tags.id == id))
    tags_edited_record = query.first()

    if tags_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "slug": slug,
            "color_hex": color_hex,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(tags_edited_record, key, value)

        db.commit()

        db.refresh(tags_edited_record)

        tags_edited_record = (
            tags_edited_record.to_dict()
            if hasattr(tags_edited_record, "to_dict")
            else vars(tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tags_edited_record": tags_edited_record},
    }
    return res


async def get_steps(
    request: Request,
    db: Session,
):

    query = db.query(models.Steps)

    steps_all = query.all()
    steps_all = (
        [new_data.to_dict() for new_data in steps_all] if steps_all else steps_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"steps_all": steps_all},
    }
    return res


async def get_steps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Steps)
    query = query.filter(and_(models.Steps.id == id))

    steps_one = query.first()

    steps_one = (
        (steps_one.to_dict() if hasattr(steps_one, "to_dict") else vars(steps_one))
        if steps_one
        else steps_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"steps_one": steps_one},
    }
    return res


async def post_steps(
    request: Request,
    db: Session,
    raw_data: schemas.PostSteps,
):
    recipe_id: Union[int, float] = raw_data.recipe_id
    step_number: Union[int, float] = raw_data.step_number
    instruction: str = raw_data.instruction
    image_url: str = raw_data.image_url

    record_to_be_added = {
        "image_url": image_url,
        "recipe_id": recipe_id,
        "instruction": instruction,
        "step_number": step_number,
    }
    new_steps = models.Steps(**record_to_be_added)
    db.add(new_steps)
    db.commit()
    db.refresh(new_steps)
    steps_inserted_record = new_steps.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"steps_inserted_record": steps_inserted_record},
    }
    return res


async def put_steps_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStepsId,
):
    id: str = raw_data.id
    recipe_id: Union[int, float] = raw_data.recipe_id
    step_number: Union[int, float] = raw_data.step_number
    instruction: str = raw_data.instruction
    image_url: str = raw_data.image_url

    query = db.query(models.Steps)
    query = query.filter(and_(models.Steps.id == id))
    steps_edited_record = query.first()

    if steps_edited_record:
        for key, value in {
            "id": id,
            "image_url": image_url,
            "recipe_id": recipe_id,
            "instruction": instruction,
            "step_number": step_number,
        }.items():
            setattr(steps_edited_record, key, value)

        db.commit()

        db.refresh(steps_edited_record)

        steps_edited_record = (
            steps_edited_record.to_dict()
            if hasattr(steps_edited_record, "to_dict")
            else vars(steps_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"steps_edited_record": steps_edited_record},
    }
    return res


async def delete_steps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Steps)
    query = query.filter(and_(models.Steps.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        steps_deleted = record_to_delete.to_dict()
    else:
        steps_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"steps_deleted": steps_deleted},
    }
    return res


async def get_recipe_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.RecipeTags)

    recipe_tags_all = query.all()
    recipe_tags_all = (
        [new_data.to_dict() for new_data in recipe_tags_all]
        if recipe_tags_all
        else recipe_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_tags_all": recipe_tags_all},
    }
    return res


async def get_recipe_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.RecipeCategories)

    recipe_categories_all = query.all()
    recipe_categories_all = (
        [new_data.to_dict() for new_data in recipe_categories_all]
        if recipe_categories_all
        else recipe_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_categories_all": recipe_categories_all},
    }
    return res


async def get_recipe_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeTags)
    query = query.filter(and_(models.RecipeTags.id == id))

    recipe_tags_one = query.first()

    recipe_tags_one = (
        (
            recipe_tags_one.to_dict()
            if hasattr(recipe_tags_one, "to_dict")
            else vars(recipe_tags_one)
        )
        if recipe_tags_one
        else recipe_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_tags_one": recipe_tags_one},
    }
    return res


async def post_recipe_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecipeTags,
):
    recipe_id: Union[int, float] = raw_data.recipe_id
    tag_id: Union[int, float] = raw_data.tag_id

    record_to_be_added = {"tag_id": tag_id, "recipe_id": recipe_id}
    new_recipe_tags = models.RecipeTags(**record_to_be_added)
    db.add(new_recipe_tags)
    db.commit()
    db.refresh(new_recipe_tags)
    recipe_tags_inserted_record = new_recipe_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_tags_inserted_record": recipe_tags_inserted_record},
    }
    return res


async def put_recipe_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecipeTagsId,
):
    id: str = raw_data.id
    recipe_id: Union[int, float] = raw_data.recipe_id
    tag_id: Union[int, float] = raw_data.tag_id

    query = db.query(models.RecipeTags)
    query = query.filter(and_(models.RecipeTags.id == id))
    recipe_tags_edited_record = query.first()

    if recipe_tags_edited_record:
        for key, value in {"id": id, "tag_id": tag_id, "recipe_id": recipe_id}.items():
            setattr(recipe_tags_edited_record, key, value)

        db.commit()

        db.refresh(recipe_tags_edited_record)

        recipe_tags_edited_record = (
            recipe_tags_edited_record.to_dict()
            if hasattr(recipe_tags_edited_record, "to_dict")
            else vars(recipe_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_tags_edited_record": recipe_tags_edited_record},
    }
    return res


async def get_recipes(
    request: Request,
    db: Session,
):

    query = db.query(models.Recipes)

    recipes_all = query.all()
    recipes_all = (
        [new_data.to_dict() for new_data in recipes_all] if recipes_all else recipes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipes_all": recipes_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJicmFuZG9uamFja3NvbjA3NjhAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiMmZkMGYxYTEyMDY1NGE1ZWE4MWQwYzI5ZDgxYTUwZmQiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjExNCIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiQnJhbmRvbkphY2tzb24iLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODExNzI1MTgsICJleHBpcnlfdGltZSI6IDE3ODExNzI1MTh9NqqvdjvUvRAUoAQ-1lQlZwvy4oQ2AECPCXKmfdVItilHv1u6xO6ynItQmUSOxJFcsCQaMPLQNGOp1sWY8RWCAA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_6d57590e7816467582e0422a140575d2",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_recipes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Recipes)
    query = query.filter(and_(models.Recipes.id == id))

    recipes_one = query.first()

    recipes_one = (
        (
            recipes_one.to_dict()
            if hasattr(recipes_one, "to_dict")
            else vars(recipes_one)
        )
        if recipes_one
        else recipes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipes_one": recipes_one},
    }
    return res


async def post_recipes(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecipes,
):
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    title: str = raw_data.title
    description: str = raw_data.description
    cook_time_minutes: Union[int, float] = raw_data.cook_time_minutes
    prep_time_minutes: Union[int, float] = raw_data.prep_time_minutes
    servings: Union[int, float] = raw_data.servings
    difficulty: str = raw_data.difficulty
    image_url: str = raw_data.image_url
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "servings": servings,
        "image_url": image_url,
        "difficulty": difficulty,
        "category_id": category_id,
        "description": description,
        "is_featured": is_featured,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "cook_time_minutes": cook_time_minutes,
        "prep_time_minutes": prep_time_minutes,
    }
    new_recipes = models.Recipes(**record_to_be_added)
    db.add(new_recipes)
    db.commit()
    db.refresh(new_recipes)
    recipes_inserted_record = new_recipes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipes_inserted_record": recipes_inserted_record},
    }
    return res


async def put_recipes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecipesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    category_id: Union[int, float] = raw_data.category_id
    title: str = raw_data.title
    description: str = raw_data.description
    cook_time_minutes: Union[int, float] = raw_data.cook_time_minutes
    prep_time_minutes: Union[int, float] = raw_data.prep_time_minutes
    servings: Union[int, float] = raw_data.servings
    difficulty: str = raw_data.difficulty
    image_url: str = raw_data.image_url
    is_featured: Union[int, float] = raw_data.is_featured
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Recipes)
    query = query.filter(and_(models.Recipes.id == id))
    recipes_edited_record = query.first()

    if recipes_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "servings": servings,
            "image_url": image_url,
            "difficulty": difficulty,
            "category_id": category_id,
            "description": description,
            "is_featured": is_featured,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "cook_time_minutes": cook_time_minutes,
            "prep_time_minutes": prep_time_minutes,
        }.items():
            setattr(recipes_edited_record, key, value)

        db.commit()

        db.refresh(recipes_edited_record)

        recipes_edited_record = (
            recipes_edited_record.to_dict()
            if hasattr(recipes_edited_record, "to_dict")
            else vars(recipes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipes_edited_record": recipes_edited_record},
    }
    return res


async def delete_recipes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Recipes)
    query = query.filter(and_(models.Recipes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recipes_deleted = record_to_delete.to_dict()
    else:
        recipes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipes_deleted": recipes_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """LFKZmLdr2JCPqn_2LkM86geeT8gKXieBx-0Rcpxm5GI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_recipe_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeCategories)
    query = query.filter(and_(models.RecipeCategories.id == id))

    recipe_categories_one = query.first()

    recipe_categories_one = (
        (
            recipe_categories_one.to_dict()
            if hasattr(recipe_categories_one, "to_dict")
            else vars(recipe_categories_one)
        )
        if recipe_categories_one
        else recipe_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_categories_one": recipe_categories_one},
    }
    return res


async def get_ingredients(
    request: Request,
    db: Session,
):

    query = db.query(models.Ingredients)

    ingredients_all = query.all()
    ingredients_all = (
        [new_data.to_dict() for new_data in ingredients_all]
        if ingredients_all
        else ingredients_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ingredients_all": ingredients_all},
    }
    return res


async def get_ingredients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ingredients)
    query = query.filter(and_(models.Ingredients.id == id))

    ingredients_one = query.first()

    ingredients_one = (
        (
            ingredients_one.to_dict()
            if hasattr(ingredients_one, "to_dict")
            else vars(ingredients_one)
        )
        if ingredients_one
        else ingredients_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ingredients_one": ingredients_one},
    }
    return res


async def post_ingredients(
    request: Request,
    db: Session,
    raw_data: schemas.PostIngredients,
):
    recipe_id: Union[int, float] = raw_data.recipe_id
    name: str = raw_data.name
    quantity: str = raw_data.quantity
    unit: str = raw_data.unit
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "name": name,
        "unit": unit,
        "quantity": quantity,
        "recipe_id": recipe_id,
        "sort_order": sort_order,
    }
    new_ingredients = models.Ingredients(**record_to_be_added)
    db.add(new_ingredients)
    db.commit()
    db.refresh(new_ingredients)
    ingredients_inserted_record = new_ingredients.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ingredients_inserted_record": ingredients_inserted_record},
    }
    return res


async def put_ingredients_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutIngredientsId,
):
    id: str = raw_data.id
    recipe_id: Union[int, float] = raw_data.recipe_id
    name: str = raw_data.name
    quantity: str = raw_data.quantity
    unit: str = raw_data.unit
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.Ingredients)
    query = query.filter(and_(models.Ingredients.id == id))
    ingredients_edited_record = query.first()

    if ingredients_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "unit": unit,
            "quantity": quantity,
            "recipe_id": recipe_id,
            "sort_order": sort_order,
        }.items():
            setattr(ingredients_edited_record, key, value)

        db.commit()

        db.refresh(ingredients_edited_record)

        ingredients_edited_record = (
            ingredients_edited_record.to_dict()
            if hasattr(ingredients_edited_record, "to_dict")
            else vars(ingredients_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ingredients_edited_record": ingredients_edited_record},
    }
    return res


async def delete_ingredients_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Ingredients)
    query = query.filter(and_(models.Ingredients.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        ingredients_deleted = record_to_delete.to_dict()
    else:
        ingredients_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"ingredients_deleted": ingredients_deleted},
    }
    return res


async def get_collections(
    request: Request,
    db: Session,
):

    query = db.query(models.Collections)

    collections_all = query.all()
    collections_all = (
        [new_data.to_dict() for new_data in collections_all]
        if collections_all
        else collections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_all": collections_all},
    }
    return res


async def get_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Collections)
    query = query.filter(and_(models.Collections.id == id))

    collections_one = query.first()

    collections_one = (
        (
            collections_one.to_dict()
            if hasattr(collections_one, "to_dict")
            else vars(collections_one)
        )
        if collections_one
        else collections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_one": collections_one},
    }
    return res


async def post_collections(
    request: Request,
    db: Session,
    raw_data: schemas.PostCollections,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    description: str = raw_data.description
    is_public: Union[int, float] = raw_data.is_public
    cover_image_url: str = raw_data.cover_image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "title": title,
        "user_id": user_id,
        "is_public": is_public,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "cover_image_url": cover_image_url,
    }
    new_collections = models.Collections(**record_to_be_added)
    db.add(new_collections)
    db.commit()
    db.refresh(new_collections)
    collections_inserted_record = new_collections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_inserted_record": collections_inserted_record},
    }
    return res


async def put_collections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCollectionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    description: str = raw_data.description
    is_public: Union[int, float] = raw_data.is_public
    cover_image_url: str = raw_data.cover_image_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Collections)
    query = query.filter(and_(models.Collections.id == id))
    collections_edited_record = query.first()

    if collections_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "user_id": user_id,
            "is_public": is_public,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "cover_image_url": cover_image_url,
        }.items():
            setattr(collections_edited_record, key, value)

        db.commit()

        db.refresh(collections_edited_record)

        collections_edited_record = (
            collections_edited_record.to_dict()
            if hasattr(collections_edited_record, "to_dict")
            else vars(collections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_edited_record": collections_edited_record},
    }
    return res


async def delete_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Collections)
    query = query.filter(and_(models.Collections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        collections_deleted = record_to_delete.to_dict()
    else:
        collections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collections_deleted": collections_deleted},
    }
    return res


async def get_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.Categories)

    categories_all = query.all()
    categories_all = (
        [new_data.to_dict() for new_data in categories_all]
        if categories_all
        else categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_all": categories_all},
    }
    return res


async def get_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    categories_one = query.first()

    categories_one = (
        (
            categories_one.to_dict()
            if hasattr(categories_one, "to_dict")
            else vars(categories_one)
        )
        if categories_one
        else categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_one": categories_one},
    }
    return res


async def post_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategories,
):
    name: str = raw_data.name
    type: str = raw_data.type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {"name": name, "type": type, "created_at_dt": created_at_dt}
    new_categories = models.Categories(**record_to_be_added)
    db.add(new_categories)
    db.commit()
    db.refresh(new_categories)
    categories_inserted_record = new_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_inserted_record": categories_inserted_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """LFKZmLdr2JCPqn_2LkM86geeT8gKXieBx-0Rcpxm5GI="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    type: str = raw_data.type
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))
    categories_edited_record = query.first()

    if categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "type": type,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(categories_edited_record, key, value)

        db.commit()

        db.refresh(categories_edited_record)

        categories_edited_record = (
            categories_edited_record.to_dict()
            if hasattr(categories_edited_record, "to_dict")
            else vars(categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_edited_record": categories_edited_record},
    }
    return res


async def delete_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Categories)
    query = query.filter(and_(models.Categories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        categories_deleted = record_to_delete.to_dict()
    else:
        categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"categories_deleted": categories_deleted},
    }
    return res


async def get_collection_recipes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CollectionRecipes)
    query = query.filter(and_(models.CollectionRecipes.id == id))

    collection_recipes_one = query.first()

    collection_recipes_one = (
        (
            collection_recipes_one.to_dict()
            if hasattr(collection_recipes_one, "to_dict")
            else vars(collection_recipes_one)
        )
        if collection_recipes_one
        else collection_recipes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_recipes_one": collection_recipes_one},
    }
    return res


async def post_collection_recipes(
    request: Request,
    db: Session,
    raw_data: schemas.PostCollectionRecipes,
):
    collection_id: Union[int, float] = raw_data.collection_id
    recipe_id: Union[int, float] = raw_data.recipe_id
    sort_order: Union[int, float] = raw_data.sort_order
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    record_to_be_added = {
        "recipe_id": recipe_id,
        "sort_order": sort_order,
        "added_at_dt": added_at_dt,
        "collection_id": collection_id,
    }
    new_collection_recipes = models.CollectionRecipes(**record_to_be_added)
    db.add(new_collection_recipes)
    db.commit()
    db.refresh(new_collection_recipes)
    collection_recipes_inserted_record = new_collection_recipes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "collection_recipes_inserted_record": collection_recipes_inserted_record
        },
    }
    return res


async def put_collection_recipes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCollectionRecipesId,
):
    id: str = raw_data.id
    collection_id: Union[int, float] = raw_data.collection_id
    recipe_id: Union[int, float] = raw_data.recipe_id
    sort_order: Union[int, float] = raw_data.sort_order
    added_at_dt: str = convert_to_datetime(raw_data.added_at_dt)

    query = db.query(models.CollectionRecipes)
    query = query.filter(and_(models.CollectionRecipes.id == id))
    collection_recipes_edited_record = query.first()

    if collection_recipes_edited_record:
        for key, value in {
            "id": id,
            "recipe_id": recipe_id,
            "sort_order": sort_order,
            "added_at_dt": added_at_dt,
            "collection_id": collection_id,
        }.items():
            setattr(collection_recipes_edited_record, key, value)

        db.commit()

        db.refresh(collection_recipes_edited_record)

        collection_recipes_edited_record = (
            collection_recipes_edited_record.to_dict()
            if hasattr(collection_recipes_edited_record, "to_dict")
            else vars(collection_recipes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_recipes_edited_record": collection_recipes_edited_record},
    }
    return res


async def delete_collection_recipes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CollectionRecipes)
    query = query.filter(and_(models.CollectionRecipes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        collection_recipes_deleted = record_to_delete.to_dict()
    else:
        collection_recipes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"collection_recipes_deleted": collection_recipes_deleted},
    }
    return res


async def delete_recipe_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeTags)
    query = query.filter(and_(models.RecipeTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recipe_tags_deleted = record_to_delete.to_dict()
    else:
        recipe_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_tags_deleted": recipe_tags_deleted},
    }
    return res


async def post_recipe_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostRecipeCategories,
):
    recipe_id: Union[int, float] = raw_data.recipe_id
    category_id: Union[int, float] = raw_data.category_id

    record_to_be_added = {"recipe_id": recipe_id, "category_id": category_id}
    new_recipe_categories = models.RecipeCategories(**record_to_be_added)
    db.add(new_recipe_categories)
    db.commit()
    db.refresh(new_recipe_categories)
    recipe_categories_inserted_record = new_recipe_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "recipe_categories_inserted_record": recipe_categories_inserted_record
        },
    }
    return res


async def put_recipe_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRecipeCategoriesId,
):
    id: str = raw_data.id
    recipe_id: Union[int, float] = raw_data.recipe_id
    category_id: Union[int, float] = raw_data.category_id

    query = db.query(models.RecipeCategories)
    query = query.filter(and_(models.RecipeCategories.id == id))
    recipe_categories_edited_record = query.first()

    if recipe_categories_edited_record:
        for key, value in {
            "id": id,
            "recipe_id": recipe_id,
            "category_id": category_id,
        }.items():
            setattr(recipe_categories_edited_record, key, value)

        db.commit()

        db.refresh(recipe_categories_edited_record)

        recipe_categories_edited_record = (
            recipe_categories_edited_record.to_dict()
            if hasattr(recipe_categories_edited_record, "to_dict")
            else vars(recipe_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_categories_edited_record": recipe_categories_edited_record},
    }
    return res


async def delete_recipe_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RecipeCategories)
    query = query.filter(and_(models.RecipeCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        recipe_categories_deleted = record_to_delete.to_dict()
    else:
        recipe_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"recipe_categories_deleted": recipe_categories_deleted},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tags)
    query = query.filter(and_(models.Tags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tags_deleted = record_to_delete.to_dict()
    else:
        tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tags_deleted": tags_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """LFKZmLdr2JCPqn_2LkM86geeT8gKXieBx-0Rcpxm5GI=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
