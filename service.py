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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_product_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductReviews)

    product_reviews_all = query.all()
    product_reviews_all = (
        [new_data.to_dict() for new_data in product_reviews_all]
        if product_reviews_all
        else product_reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_all": product_reviews_all},
    }
    return res


async def get_shopping_carts(
    request: Request,
    db: Session,
):

    query = db.query(models.ShoppingCarts)

    shopping_carts_all = query.all()
    shopping_carts_all = (
        [new_data.to_dict() for new_data in shopping_carts_all]
        if shopping_carts_all
        else shopping_carts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shopping_carts_all": shopping_carts_all},
    }
    return res


async def get_shop_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopOrderItems)

    shop_order_items_all = query.all()
    shop_order_items_all = (
        [new_data.to_dict() for new_data in shop_order_items_all]
        if shop_order_items_all
        else shop_order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_all": shop_order_items_all},
    }
    return res


async def get_product_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductCategories)

    product_categories_all = query.all()
    product_categories_all = (
        [new_data.to_dict() for new_data in product_categories_all]
        if product_categories_all
        else product_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_categories_all": product_categories_all},
    }
    return res


async def get_product_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductCategories)
    query = query.filter(and_(models.ProductCategories.id == id))

    product_categories_one = query.first()

    product_categories_one = (
        (
            product_categories_one.to_dict()
            if hasattr(product_categories_one, "to_dict")
            else vars(product_categories_one)
        )
        if product_categories_one
        else product_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_categories_one": product_categories_one},
    }
    return res


async def post_product_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductCategories,
):
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "description": description,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_product_categories = models.ProductCategories(**record_to_be_added)
    db.add(new_product_categories)
    db.commit()
    db.refresh(new_product_categories)
    product_categories_inserted_record = new_product_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "product_categories_inserted_record": product_categories_inserted_record
        },
    }
    return res


async def put_product_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    description: str = raw_data.description
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ProductCategories)
    query = query.filter(and_(models.ProductCategories.id == id))
    product_categories_edited_record = query.first()

    if product_categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "description": description,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(product_categories_edited_record, key, value)

        db.commit()

        db.refresh(product_categories_edited_record)

        product_categories_edited_record = (
            product_categories_edited_record.to_dict()
            if hasattr(product_categories_edited_record, "to_dict")
            else vars(product_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_categories_edited_record": product_categories_edited_record},
    }
    return res


async def delete_product_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductCategories)
    query = query.filter(and_(models.ProductCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_categories_deleted = record_to_delete.to_dict()
    else:
        product_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_categories_deleted": product_categories_deleted},
    }
    return res


async def get_promo_coupons(
    request: Request,
    db: Session,
):

    query = db.query(models.PromoCoupons)

    promo_coupons_all = query.all()
    promo_coupons_all = (
        [new_data.to_dict() for new_data in promo_coupons_all]
        if promo_coupons_all
        else promo_coupons_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_coupons_all": promo_coupons_all},
    }
    return res


async def get_promo_coupons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoCoupons)
    query = query.filter(and_(models.PromoCoupons.id == id))

    promo_coupons_one = query.first()

    promo_coupons_one = (
        (
            promo_coupons_one.to_dict()
            if hasattr(promo_coupons_one, "to_dict")
            else vars(promo_coupons_one)
        )
        if promo_coupons_one
        else promo_coupons_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_coupons_one": promo_coupons_one},
    }
    return res


async def post_promo_coupons(
    request: Request,
    db: Session,
    raw_data: schemas.PostPromoCoupons,
):
    code: str = raw_data.code
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    min_purchase_amount: float = raw_data.min_purchase_amount
    usage_limit: Union[int, float] = raw_data.usage_limit
    used_count: Union[int, float] = raw_data.used_count
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "code": code,
        "is_active": is_active,
        "used_count": used_count,
        "usage_limit": usage_limit,
        "created_at_dt": created_at_dt,
        "discount_type": discount_type,
        "expires_at_dt": expires_at_dt,
        "updated_at_dt": updated_at_dt,
        "discount_value": discount_value,
        "min_purchase_amount": min_purchase_amount,
    }
    new_promo_coupons = models.PromoCoupons(**record_to_be_added)
    db.add(new_promo_coupons)
    db.commit()
    db.refresh(new_promo_coupons)
    promo_coupons_inserted_record = new_promo_coupons.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_coupons_inserted_record": promo_coupons_inserted_record},
    }
    return res


async def put_promo_coupons_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromoCouponsId,
):
    id: str = raw_data.id
    code: str = raw_data.code
    discount_type: str = raw_data.discount_type
    discount_value: float = raw_data.discount_value
    min_purchase_amount: float = raw_data.min_purchase_amount
    usage_limit: Union[int, float] = raw_data.usage_limit
    used_count: Union[int, float] = raw_data.used_count
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PromoCoupons)
    query = query.filter(and_(models.PromoCoupons.id == id))
    promo_coupons_edited_record = query.first()

    if promo_coupons_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "is_active": is_active,
            "used_count": used_count,
            "usage_limit": usage_limit,
            "created_at_dt": created_at_dt,
            "discount_type": discount_type,
            "expires_at_dt": expires_at_dt,
            "updated_at_dt": updated_at_dt,
            "discount_value": discount_value,
            "min_purchase_amount": min_purchase_amount,
        }.items():
            setattr(promo_coupons_edited_record, key, value)

        db.commit()

        db.refresh(promo_coupons_edited_record)

        promo_coupons_edited_record = (
            promo_coupons_edited_record.to_dict()
            if hasattr(promo_coupons_edited_record, "to_dict")
            else vars(promo_coupons_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_coupons_edited_record": promo_coupons_edited_record},
    }
    return res


async def get_shopping_carts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShoppingCarts)
    query = query.filter(and_(models.ShoppingCarts.id == id))

    shopping_carts_one = query.first()

    shopping_carts_one = (
        (
            shopping_carts_one.to_dict()
            if hasattr(shopping_carts_one, "to_dict")
            else vars(shopping_carts_one)
        )
        if shopping_carts_one
        else shopping_carts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shopping_carts_one": shopping_carts_one},
    }
    return res


async def post_shopping_carts(
    request: Request,
    db: Session,
    raw_data: schemas.PostShoppingCarts,
):
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_shopping_carts = models.ShoppingCarts(**record_to_be_added)
    db.add(new_shopping_carts)
    db.commit()
    db.refresh(new_shopping_carts)
    shopping_carts_inserted_record = new_shopping_carts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shopping_carts_inserted_record": shopping_carts_inserted_record},
    }
    return res


async def put_shopping_carts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShoppingCartsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ShoppingCarts)
    query = query.filter(and_(models.ShoppingCarts.id == id))
    shopping_carts_edited_record = query.first()

    if shopping_carts_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(shopping_carts_edited_record, key, value)

        db.commit()

        db.refresh(shopping_carts_edited_record)

        shopping_carts_edited_record = (
            shopping_carts_edited_record.to_dict()
            if hasattr(shopping_carts_edited_record, "to_dict")
            else vars(shopping_carts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shopping_carts_edited_record": shopping_carts_edited_record},
    }
    return res


async def delete_shopping_carts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShoppingCarts)
    query = query.filter(and_(models.ShoppingCarts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shopping_carts_deleted = record_to_delete.to_dict()
    else:
        shopping_carts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shopping_carts_deleted": shopping_carts_deleted},
    }
    return res


async def get_shop_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.ShopOrders)

    shop_orders_all = query.all()
    shop_orders_all = (
        [new_data.to_dict() for new_data in shop_orders_all]
        if shop_orders_all
        else shop_orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_all": shop_orders_all},
    }
    return res


async def get_shop_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrders)
    query = query.filter(and_(models.ShopOrders.id == id))

    shop_orders_one = query.first()

    shop_orders_one = (
        (
            shop_orders_one.to_dict()
            if hasattr(shop_orders_one, "to_dict")
            else vars(shop_orders_one)
        )
        if shop_orders_one
        else shop_orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_one": shop_orders_one},
    }
    return res


async def post_shop_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopOrders,
):
    user_id: Union[int, float] = raw_data.user_id
    order_number: str = raw_data.order_number
    status: str = raw_data.status
    payment_status: str = raw_data.payment_status
    subtotal: float = raw_data.subtotal
    discount_amount: float = raw_data.discount_amount
    shipping_fee: float = raw_data.shipping_fee
    total_amount: float = raw_data.total_amount
    shipping_address_json: str = raw_data.shipping_address_json
    coupon_code: str = raw_data.coupon_code
    tracking_number: str = raw_data.tracking_number
    shipped_at_dt: str = convert_to_datetime(raw_data.shipped_at_dt)
    delivered_at_dt: str = convert_to_datetime(raw_data.delivered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "subtotal": subtotal,
        "coupon_code": coupon_code,
        "order_number": order_number,
        "shipping_fee": shipping_fee,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "shipped_at_dt": shipped_at_dt,
        "updated_at_dt": updated_at_dt,
        "payment_status": payment_status,
        "delivered_at_dt": delivered_at_dt,
        "discount_amount": discount_amount,
        "tracking_number": tracking_number,
        "shipping_address_json": shipping_address_json,
    }
    new_shop_orders = models.ShopOrders(**record_to_be_added)
    db.add(new_shop_orders)
    db.commit()
    db.refresh(new_shop_orders)
    shop_orders_inserted_record = new_shop_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_inserted_record": shop_orders_inserted_record},
    }
    return res


async def put_shop_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopOrdersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    order_number: str = raw_data.order_number
    status: str = raw_data.status
    payment_status: str = raw_data.payment_status
    subtotal: float = raw_data.subtotal
    discount_amount: float = raw_data.discount_amount
    shipping_fee: float = raw_data.shipping_fee
    total_amount: float = raw_data.total_amount
    shipping_address_json: str = raw_data.shipping_address_json
    coupon_code: str = raw_data.coupon_code
    tracking_number: str = raw_data.tracking_number
    shipped_at_dt: str = convert_to_datetime(raw_data.shipped_at_dt)
    delivered_at_dt: str = convert_to_datetime(raw_data.delivered_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ShopOrders)
    query = query.filter(and_(models.ShopOrders.id == id))
    shop_orders_edited_record = query.first()

    if shop_orders_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "subtotal": subtotal,
            "coupon_code": coupon_code,
            "order_number": order_number,
            "shipping_fee": shipping_fee,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "shipped_at_dt": shipped_at_dt,
            "updated_at_dt": updated_at_dt,
            "payment_status": payment_status,
            "delivered_at_dt": delivered_at_dt,
            "discount_amount": discount_amount,
            "tracking_number": tracking_number,
            "shipping_address_json": shipping_address_json,
        }.items():
            setattr(shop_orders_edited_record, key, value)

        db.commit()

        db.refresh(shop_orders_edited_record)

        shop_orders_edited_record = (
            shop_orders_edited_record.to_dict()
            if hasattr(shop_orders_edited_record, "to_dict")
            else vars(shop_orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_edited_record": shop_orders_edited_record},
    }
    return res


async def get_product_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))

    product_reviews_one = query.first()

    product_reviews_one = (
        (
            product_reviews_one.to_dict()
            if hasattr(product_reviews_one, "to_dict")
            else vars(product_reviews_one)
        )
        if product_reviews_one
        else product_reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_one": product_reviews_one},
    }
    return res


async def post_product_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductReviews,
):
    product_id: Union[int, float] = raw_data.product_id
    user_id: Union[int, float] = raw_data.user_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    is_verified_purchase: Union[int, float] = raw_data.is_verified_purchase
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "user_id": user_id,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "is_verified_purchase": is_verified_purchase,
    }
    new_product_reviews = models.ProductReviews(**record_to_be_added)
    db.add(new_product_reviews)
    db.commit()
    db.refresh(new_product_reviews)
    product_reviews_inserted_record = new_product_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_inserted_record": product_reviews_inserted_record},
    }
    return res


async def put_product_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductReviewsId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    user_id: Union[int, float] = raw_data.user_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    is_verified_purchase: Union[int, float] = raw_data.is_verified_purchase
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))
    product_reviews_edited_record = query.first()

    if product_reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "user_id": user_id,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "is_verified_purchase": is_verified_purchase,
        }.items():
            setattr(product_reviews_edited_record, key, value)

        db.commit()

        db.refresh(product_reviews_edited_record)

        product_reviews_edited_record = (
            product_reviews_edited_record.to_dict()
            if hasattr(product_reviews_edited_record, "to_dict")
            else vars(product_reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_edited_record": product_reviews_edited_record},
    }
    return res


async def delete_product_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_reviews_deleted = record_to_delete.to_dict()
    else:
        product_reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_deleted": product_reviews_deleted},
    }
    return res


async def get_shop_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrderItems)
    query = query.filter(and_(models.ShopOrderItems.id == id))

    shop_order_items_one = query.first()

    shop_order_items_one = (
        (
            shop_order_items_one.to_dict()
            if hasattr(shop_order_items_one, "to_dict")
            else vars(shop_order_items_one)
        )
        if shop_order_items_one
        else shop_order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_one": shop_order_items_one},
    }
    return res


async def post_shop_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostShopOrderItems,
):
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    total_price: float = raw_data.total_price

    record_to_be_added = {
        "order_id": order_id,
        "quantity": quantity,
        "product_id": product_id,
        "unit_price": unit_price,
        "total_price": total_price,
    }
    new_shop_order_items = models.ShopOrderItems(**record_to_be_added)
    db.add(new_shop_order_items)
    db.commit()
    db.refresh(new_shop_order_items)
    shop_order_items_inserted_record = new_shop_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_inserted_record": shop_order_items_inserted_record},
    }
    return res


async def put_shop_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutShopOrderItemsId,
):
    id: str = raw_data.id
    order_id: Union[int, float] = raw_data.order_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    total_price: float = raw_data.total_price

    query = db.query(models.ShopOrderItems)
    query = query.filter(and_(models.ShopOrderItems.id == id))
    shop_order_items_edited_record = query.first()

    if shop_order_items_edited_record:
        for key, value in {
            "id": id,
            "order_id": order_id,
            "quantity": quantity,
            "product_id": product_id,
            "unit_price": unit_price,
            "total_price": total_price,
        }.items():
            setattr(shop_order_items_edited_record, key, value)

        db.commit()

        db.refresh(shop_order_items_edited_record)

        shop_order_items_edited_record = (
            shop_order_items_edited_record.to_dict()
            if hasattr(shop_order_items_edited_record, "to_dict")
            else vars(shop_order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_edited_record": shop_order_items_edited_record},
    }
    return res


async def delete_shop_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrderItems)
    query = query.filter(and_(models.ShopOrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_order_items_deleted = record_to_delete.to_dict()
    else:
        shop_order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_order_items_deleted": shop_order_items_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ1bWFhbmlsLnlhdGhhbUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICIzNmFkZjVjZTUyYzY0NDMzOTRjNzUwYmIzZmVjODM0OCIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBbmlsWWF0aGFtIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg3MzA4Nzc4LCAiZXhwaXJ5X3RpbWUiOiAxNzg3MzA4Nzc4fU3XFtLv52_pRmIFFB1YkDbpBxvgniesFIgMYuR38czDoaMPcsB4TDGnamQ-_kZtagoDbhxuwLrDTGbuxRIhnQo",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_61f1605999f24a4a945f7948cf5fd5ae",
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

    secret_key = """C_GNfyOM_0lGCBOFpuZBIGg8kNJkC8_MZSWbHABJo6k="""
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


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "full_name": full_name,
        "phone_number": phone_number,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "full_name": full_name,
            "phone_number": phone_number,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def delete_promo_coupons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoCoupons)
    query = query.filter(and_(models.PromoCoupons.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        promo_coupons_deleted = record_to_delete.to_dict()
    else:
        promo_coupons_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_coupons_deleted": promo_coupons_deleted},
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

    secret_key = """C_GNfyOM_0lGCBOFpuZBIGg8kNJkC8_MZSWbHABJo6k="""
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


async def delete_shop_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ShopOrders)
    query = query.filter(and_(models.ShopOrders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        shop_orders_deleted = record_to_delete.to_dict()
    else:
        shop_orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"shop_orders_deleted": shop_orders_deleted},
    }
    return res


async def delete_catalog_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CatalogProducts)
    query = query.filter(and_(models.CatalogProducts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        catalog_products_deleted = record_to_delete.to_dict()
    else:
        catalog_products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_deleted": catalog_products_deleted},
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
            """C_GNfyOM_0lGCBOFpuZBIGg8kNJkC8_MZSWbHABJo6k=""",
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


async def get_product_images(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductImages)

    product_images_all = query.all()
    product_images_all = (
        [new_data.to_dict() for new_data in product_images_all]
        if product_images_all
        else product_images_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_all": product_images_all},
    }
    return res


async def get_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    product_images_one = query.first()

    product_images_one = (
        (
            product_images_one.to_dict()
            if hasattr(product_images_one, "to_dict")
            else vars(product_images_one)
        )
        if product_images_one
        else product_images_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_one": product_images_one},
    }
    return res


async def post_product_images(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductImages,
):
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    alt_text: str = raw_data.alt_text
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "alt_text": alt_text,
        "image_url": image_url,
        "product_id": product_id,
        "sort_order": sort_order,
        "created_at_dt": created_at_dt,
    }
    new_product_images = models.ProductImages(**record_to_be_added)
    db.add(new_product_images)
    db.commit()
    db.refresh(new_product_images)
    product_images_inserted_record = new_product_images.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_inserted_record": product_images_inserted_record},
    }
    return res


async def put_product_images_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductImagesId,
):
    id: str = raw_data.id
    product_id: Union[int, float] = raw_data.product_id
    image_url: str = raw_data.image_url
    alt_text: str = raw_data.alt_text
    sort_order: Union[int, float] = raw_data.sort_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))
    product_images_edited_record = query.first()

    if product_images_edited_record:
        for key, value in {
            "id": id,
            "alt_text": alt_text,
            "image_url": image_url,
            "product_id": product_id,
            "sort_order": sort_order,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(product_images_edited_record, key, value)

        db.commit()

        db.refresh(product_images_edited_record)

        product_images_edited_record = (
            product_images_edited_record.to_dict()
            if hasattr(product_images_edited_record, "to_dict")
            else vars(product_images_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_edited_record": product_images_edited_record},
    }
    return res


async def delete_product_images_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductImages)
    query = query.filter(and_(models.ProductImages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_images_deleted = record_to_delete.to_dict()
    else:
        product_images_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_images_deleted": product_images_deleted},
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


async def get_cart_items(
    request: Request,
    db: Session,
):

    query = db.query(models.CartItems)

    cart_items_all = query.all()
    cart_items_all = (
        [new_data.to_dict() for new_data in cart_items_all]
        if cart_items_all
        else cart_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_all": cart_items_all},
    }
    return res


async def get_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))

    cart_items_one = query.first()

    cart_items_one = (
        (
            cart_items_one.to_dict()
            if hasattr(cart_items_one, "to_dict")
            else vars(cart_items_one)
        )
        if cart_items_one
        else cart_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_one": cart_items_one},
    }
    return res


async def post_cart_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostCartItems,
):
    cart_id: Union[int, float] = raw_data.cart_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    price_snapshot: float = raw_data.price_snapshot
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "cart_id": cart_id,
        "quantity": quantity,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "price_snapshot": price_snapshot,
    }
    new_cart_items = models.CartItems(**record_to_be_added)
    db.add(new_cart_items)
    db.commit()
    db.refresh(new_cart_items)
    cart_items_inserted_record = new_cart_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_inserted_record": cart_items_inserted_record},
    }
    return res


async def put_cart_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCartItemsId,
):
    id: str = raw_data.id
    cart_id: Union[int, float] = raw_data.cart_id
    product_id: Union[int, float] = raw_data.product_id
    quantity: Union[int, float] = raw_data.quantity
    price_snapshot: float = raw_data.price_snapshot
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))
    cart_items_edited_record = query.first()

    if cart_items_edited_record:
        for key, value in {
            "id": id,
            "cart_id": cart_id,
            "quantity": quantity,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "price_snapshot": price_snapshot,
        }.items():
            setattr(cart_items_edited_record, key, value)

        db.commit()

        db.refresh(cart_items_edited_record)

        cart_items_edited_record = (
            cart_items_edited_record.to_dict()
            if hasattr(cart_items_edited_record, "to_dict")
            else vars(cart_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_edited_record": cart_items_edited_record},
    }
    return res


async def delete_cart_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CartItems)
    query = query.filter(and_(models.CartItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cart_items_deleted = record_to_delete.to_dict()
    else:
        cart_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cart_items_deleted": cart_items_deleted},
    }
    return res


async def get_catalog_products(
    request: Request,
    db: Session,
):

    query = db.query(models.CatalogProducts)

    catalog_products_all = query.all()
    catalog_products_all = (
        [new_data.to_dict() for new_data in catalog_products_all]
        if catalog_products_all
        else catalog_products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_all": catalog_products_all},
    }
    return res


async def get_catalog_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CatalogProducts)
    query = query.filter(and_(models.CatalogProducts.id == id))

    catalog_products_one = query.first()

    catalog_products_one = (
        (
            catalog_products_one.to_dict()
            if hasattr(catalog_products_one, "to_dict")
            else vars(catalog_products_one)
        )
        if catalog_products_one
        else catalog_products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_one": catalog_products_one},
    }
    return res


async def post_catalog_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostCatalogProducts,
):
    category_id: Union[int, float] = raw_data.category_id
    sku: str = raw_data.sku
    name: str = raw_data.name
    description: str = raw_data.description
    price: float = raw_data.price
    compare_price: float = raw_data.compare_price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    rating_avg: float = raw_data.rating_avg
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "sku": sku,
        "name": name,
        "price": price,
        "is_active": is_active,
        "rating_avg": rating_avg,
        "category_id": category_id,
        "description": description,
        "compare_price": compare_price,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "stock_quantity": stock_quantity,
    }
    new_catalog_products = models.CatalogProducts(**record_to_be_added)
    db.add(new_catalog_products)
    db.commit()
    db.refresh(new_catalog_products)
    catalog_products_inserted_record = new_catalog_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_inserted_record": catalog_products_inserted_record},
    }
    return res


async def put_catalog_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCatalogProductsId,
):
    id: str = raw_data.id
    category_id: Union[int, float] = raw_data.category_id
    sku: str = raw_data.sku
    name: str = raw_data.name
    description: str = raw_data.description
    price: float = raw_data.price
    compare_price: float = raw_data.compare_price
    stock_quantity: Union[int, float] = raw_data.stock_quantity
    rating_avg: float = raw_data.rating_avg
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.CatalogProducts)
    query = query.filter(and_(models.CatalogProducts.id == id))
    catalog_products_edited_record = query.first()

    if catalog_products_edited_record:
        for key, value in {
            "id": id,
            "sku": sku,
            "name": name,
            "price": price,
            "is_active": is_active,
            "rating_avg": rating_avg,
            "category_id": category_id,
            "description": description,
            "compare_price": compare_price,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "stock_quantity": stock_quantity,
        }.items():
            setattr(catalog_products_edited_record, key, value)

        db.commit()

        db.refresh(catalog_products_edited_record)

        catalog_products_edited_record = (
            catalog_products_edited_record.to_dict()
            if hasattr(catalog_products_edited_record, "to_dict")
            else vars(catalog_products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"catalog_products_edited_record": catalog_products_edited_record},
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
