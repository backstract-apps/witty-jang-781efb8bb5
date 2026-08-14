from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CartItems(BaseModel):
    cart_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: int
    price_snapshot: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCartItems(BaseModel):
    cart_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: int
    price_snapshot: float
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class CatalogProducts(BaseModel):
    category_id: Optional[Union[int, float]]=None
    sku: Optional[str]=None
    name: str
    description: Optional[str]=None
    price: float
    compare_price: Optional[float]=None
    stock_quantity: Optional[Union[int, float]]=None
    rating_avg: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadCatalogProducts(BaseModel):
    category_id: Optional[Union[int, float]]=None
    sku: Optional[str]=None
    name: str
    description: Optional[str]=None
    price: float
    compare_price: Optional[float]=None
    stock_quantity: Optional[Union[int, float]]=None
    rating_avg: Optional[float]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductCategories(BaseModel):
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProductCategories(BaseModel):
    name: str
    description: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductImages(BaseModel):
    product_id: Optional[Union[int, float]]=None
    image_url: str
    alt_text: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadProductImages(BaseModel):
    product_id: Optional[Union[int, float]]=None
    image_url: str
    alt_text: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProductReviews(BaseModel):
    product_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    rating: int
    comment: Optional[str]=None
    is_verified_purchase: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProductReviews(BaseModel):
    product_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    rating: int
    comment: Optional[str]=None
    is_verified_purchase: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PromoCoupons(BaseModel):
    code: str
    discount_type: str
    discount_value: float
    min_purchase_amount: Optional[float]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    expires_at_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPromoCoupons(BaseModel):
    code: str
    discount_type: str
    discount_value: float
    min_purchase_amount: Optional[float]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    expires_at_dt: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShopOrderItems(BaseModel):
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: int
    unit_price: float
    total_price: float


class ReadShopOrderItems(BaseModel):
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: int
    unit_price: float
    total_price: float
    class Config:
        from_attributes = True


class ShopOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    order_number: str
    status: Optional[str]=None
    payment_status: Optional[str]=None
    subtotal: float
    discount_amount: Optional[float]=None
    shipping_fee: Optional[float]=None
    total_amount: float
    shipping_address_json: Optional[str]=None
    coupon_code: Optional[str]=None
    tracking_number: Optional[str]=None
    shipped_at_dt: Optional[Any]=None
    delivered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadShopOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    order_number: str
    status: Optional[str]=None
    payment_status: Optional[str]=None
    subtotal: float
    discount_amount: Optional[float]=None
    shipping_fee: Optional[float]=None
    total_amount: float
    shipping_address_json: Optional[str]=None
    coupon_code: Optional[str]=None
    tracking_number: Optional[str]=None
    shipped_at_dt: Optional[Any]=None
    delivered_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ShoppingCarts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadShoppingCarts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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




class PostProductCategories(BaseModel):
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPromoCoupons(BaseModel):
    code: str = Field(..., max_length=50)
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    min_purchase_amount: Optional[Any]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    expires_at_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPromoCouponsId(BaseModel):
    id: str = Field(..., max_length=100)
    code: str = Field(..., max_length=50)
    discount_type: str = Field(..., max_length=20)
    discount_value: Any = Field(...)
    min_purchase_amount: Optional[Any]=None
    usage_limit: Optional[Union[int, float]]=None
    used_count: Optional[Union[int, float]]=None
    expires_at_dt: Optional[str]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShoppingCarts(BaseModel):
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShoppingCartsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShopOrders(BaseModel):
    user_id: Optional[Union[int, float]]=None
    order_number: str = Field(..., max_length=50)
    status: Optional[str]=None
    payment_status: Optional[str]=None
    subtotal: Any = Field(...)
    discount_amount: Optional[Any]=None
    shipping_fee: Optional[Any]=None
    total_amount: Any = Field(...)
    shipping_address_json: Optional[str]=None
    coupon_code: Optional[str]=None
    tracking_number: Optional[str]=None
    shipped_at_dt: Optional[str]=None
    delivered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutShopOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    order_number: str = Field(..., max_length=50)
    status: Optional[str]=None
    payment_status: Optional[str]=None
    subtotal: Any = Field(...)
    discount_amount: Optional[Any]=None
    shipping_fee: Optional[Any]=None
    total_amount: Any = Field(...)
    shipping_address_json: Optional[str]=None
    coupon_code: Optional[str]=None
    tracking_number: Optional[str]=None
    shipped_at_dt: Optional[str]=None
    delivered_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductReviews(BaseModel):
    product_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    is_verified_purchase: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Optional[Union[int, float]]=None
    user_id: Optional[Union[int, float]]=None
    rating: Union[int, float] = Field(...)
    comment: Optional[str]=None
    is_verified_purchase: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostShopOrderItems(BaseModel):
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    total_price: Any = Field(...)

    class Config:
        from_attributes = True



class PutShopOrderItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    order_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    unit_price: Any = Field(...)
    total_price: Any = Field(...)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    full_name: Optional[str]=None
    phone_number: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProductImages(BaseModel):
    product_id: Optional[Union[int, float]]=None
    image_url: str = Field(..., max_length=500)
    alt_text: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductImagesId(BaseModel):
    id: str = Field(..., max_length=100)
    product_id: Optional[Union[int, float]]=None
    image_url: str = Field(..., max_length=500)
    alt_text: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostCartItems(BaseModel):
    cart_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    price_snapshot: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCartItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    cart_id: Optional[Union[int, float]]=None
    product_id: Optional[Union[int, float]]=None
    quantity: Union[int, float] = Field(...)
    price_snapshot: Any = Field(...)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCatalogProducts(BaseModel):
    category_id: Optional[Union[int, float]]=None
    sku: Optional[str]=None
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price: Any = Field(...)
    compare_price: Optional[Any]=None
    stock_quantity: Optional[Union[int, float]]=None
    rating_avg: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCatalogProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    category_id: Optional[Union[int, float]]=None
    sku: Optional[str]=None
    name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price: Any = Field(...)
    compare_price: Optional[Any]=None
    stock_quantity: Optional[Union[int, float]]=None
    rating_avg: Optional[Any]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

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



# Query Parameter Validation Schemas

class GetProductCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_product_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPromoCouponsIdQueryParams(BaseModel):
    """Query parameter validation for get_promo_coupons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShoppingCartsIdQueryParams(BaseModel):
    """Query parameter validation for get_shopping_carts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShoppingCartsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shopping_carts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_product_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetShopOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_shop_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopOrderItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_order_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePromoCouponsIdQueryParams(BaseModel):
    """Query parameter validation for delete_promo_coupons_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteShopOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_shop_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCatalogProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_catalog_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for get_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductImagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_product_images_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCartItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cart_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCatalogProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_catalog_products_id"""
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
