from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
import math

app = FastAPI(title="TrendZone Fashion Store", version="1.0.0")

# ─────────────────────────────────────────────
#  DATA STORE
# ─────────────────────────────────────────────

products = [
    {"id": 1, "name": "Classic White Tee",   "brand": "Zara",    "category": "Tops",      "price": 799,  "sizes_available": ["S", "M", "L", "XL"], "in_stock": True},
    {"id": 2, "name": "Slim Fit Jeans",       "brand": "Levi's",  "category": "Bottoms",   "price": 2499, "sizes_available": ["28", "30", "32", "34"], "in_stock": True},
    {"id": 3, "name": "Floral Summer Dress",  "brand": "H&M",     "category": "Dresses",   "price": 1599, "sizes_available": ["XS", "S", "M"], "in_stock": True},
    {"id": 4, "name": "Leather Ankle Boots",  "brand": "Aldo",    "category": "Footwear",  "price": 3999, "sizes_available": ["6", "7", "8", "9"], "in_stock": True},
    {"id": 5, "name": "Oversized Hoodie",     "brand": "Zara",    "category": "Tops",      "price": 1999, "sizes_available": ["M", "L", "XL", "XXL"], "in_stock": False},
    {"id": 6, "name": "Pleated Midi Skirt",   "brand": "Mango",   "category": "Bottoms",   "price": 1299, "sizes_available": ["XS", "S", "M", "L"], "in_stock": True},
    {"id": 7, "name": "Denim Jacket",         "brand": "Levi's",  "category": "Outerwear", "price": 3499, "sizes_available": ["S", "M", "L"], "in_stock": True},
    {"id": 8, "name": "Silk Blouse",          "brand": "Mango",   "category": "Tops",      "price": 2199, "sizes_available": ["XS", "S", "M", "L"], "in_stock": True},
]

orders = []
order_counter = 1

wishlist = []

product_counter = len(products) + 1


# ─────────────────────────────────────────────
#  HELPER FUNCTIONS  (Day 3)
# ─────────────────────────────────────────────

def find_product(product_id: int):
    """Return product dict or None."""
    for p in products:
        if p["id"] == product_id:
            return p
    return None


def calculate_total(price: int, quantity: int, is_member: bool) -> dict:
    """
    Compute order total.
    Members get 10% discount.
    Returns original_price, discount_amount, final_price.
    """
    original = price * quantity
    discount = round(original * 0.10) if is_member else 0
    final = original - discount
    return {
        "original_price": original,
        "discount_applied": discount,
        "final_price": final,
    }


def filter_products_logic(
    data: list,
    category: Optional[str],
    brand: Optional[str],
    max_price: Optional[int],
    in_stock: Optional[bool],
) -> list:
    """Apply optional filters with is not None checks."""
    result = data[:]
    if category is not None:
        result = [p for p in result if p["category"].lower() == category.lower()]
    if brand is not None:
        result = [p for p in result if p["brand"].lower() == brand.lower()]
    if max_price is not None:
        result = [p for p in result if p["price"] <= max_price]
    if in_stock is not None:
        result = [p for p in result if p["in_stock"] == in_stock]
    return result


# ─────────────────────────────────────────────
#  PYDANTIC MODELS
# ─────────────────────────────────────────────

class OrderRequest(BaseModel):
    """Day 2 – POST /orders  (Q6 base model)"""
    customer_name: str = Field(..., min_length=2)
    product_id: int = Field(..., gt=0)
    size: str = Field(..., min_length=1)
    quantity: int = Field(..., gt=0)
    delivery_address: str = Field(..., min_length=5)
    payment_method: str = Field(default="card")
    is_member: bool = Field(default=False)        # Q9 extension


class NewProduct(BaseModel):
    """Day 4 – POST /products  (Q11)"""
    name: str = Field(..., min_length=2)
    brand: str = Field(..., min_length=2)
    category: str = Field(..., min_length=2)
    price: int = Field(..., gt=0)
    sizes_available: List[str]
    in_stock: bool = Field(default=True)


class WishlistOrderAllRequest(BaseModel):
    """Day 5 – POST /wishlist/order-all  (Q15)"""
    customer_name: str = Field(..., min_length=2)
    delivery_address: str = Field(..., min_length=5)


# ─────────────────────────────────────────────
#  Q1 — Home Route  (Day 1)
# ─────────────────────────────────────────────

@app.get("/")
def home():
    return {"message": "Welcome to TrendZone Fashion Store"}


# ─────────────────────────────────────────────
#  Q2 — GET all products  (Day 1)
# ─────────────────────────────────────────────

@app.get("/products")
def get_all_products():
    in_stock_count = sum(1 for p in products if p["in_stock"])
    return {
        "total": len(products),
        "in_stock_count": in_stock_count,
        "products": products,
    }


# ─────────────────────────────────────────────
#  Q5 — Summary endpoint  (Day 1)  — FIXED route, must come before /{id}
# ─────────────────────────────────────────────

@app.get("/products/summary")
def products_summary():
    categories = {}
    for p in products:
        categories[p["category"]] = categories.get(p["category"], 0) + 1
    most_expensive = max(products, key=lambda p: p["price"])
    cheapest = min(products, key=lambda p: p["price"])
    return {
        "total_products": len(products),
        "in_stock_count": sum(1 for p in products if p["in_stock"]),
        "most_expensive": most_expensive["name"],
        "most_expensive_price": most_expensive["price"],
        "cheapest_product": cheapest["name"],
        "cheapest_price": cheapest["price"],
        "count_by_category": categories,
    }


# ─────────────────────────────────────────────
#  Q10 — Filter products  (Day 3)  — FIXED route
# ─────────────────────────────────────────────

@app.get("/products/filter")
def filter_products(
    category: Optional[str] = Query(default=None),
    brand: Optional[str] = Query(default=None),
    max_price: Optional[int] = Query(default=None),
    in_stock: Optional[bool] = Query(default=None),
):
    result = filter_products_logic(products, category, brand, max_price, in_stock)
    return {"total": len(result), "products": result}


# ─────────────────────────────────────────────
#  Q16 — Search products  (Day 6)  — FIXED route
# ─────────────────────────────────────────────

@app.get("/products/search")
def search_products(keyword: str = Query(..., min_length=1)):
    kw = keyword.lower()
    matches = [
        p for p in products
        if kw in p["name"].lower()
        or kw in p["brand"].lower()
        or kw in p["category"].lower()
    ]
    if not matches:
        return {"message": f"No products found matching '{keyword}'", "total_found": 0, "products": []}
    return {"total_found": len(matches), "products": matches}


# ─────────────────────────────────────────────
#  Q17 — Sort products  (Day 6)  — FIXED route
# ─────────────────────────────────────────────

@app.get("/products/sort")
def sort_products(
    sort_by: str = Query(default="price", description="price | name | brand | category"),
    order: str = Query(default="asc", description="asc | desc"),
):
    valid_sort_fields = ["price", "name", "brand", "category"]
    if sort_by not in valid_sort_fields:
        raise HTTPException(status_code=400, detail=f"sort_by must be one of {valid_sort_fields}")
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="order must be 'asc' or 'desc'")
    reverse = order == "desc"
    sorted_list = sorted(products, key=lambda p: p[sort_by], reverse=reverse)
    return {
        "sort_by": sort_by,
        "order": order,
        "total": len(sorted_list),
        "products": sorted_list,
    }


# ─────────────────────────────────────────────
#  Q18 — Paginate products  (Day 6)  — FIXED route
# ─────────────────────────────────────────────

@app.get("/products/page")
def paginate_products(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=3, ge=1),
):
    total = len(products)
    total_pages = math.ceil(total / limit)
    start = (page - 1) * limit
    end = start + limit
    paginated = products[start:end]
    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "products": paginated,
    }


# ─────────────────────────────────────────────
#  Q20 — Browse combined  (Day 6 + Day 3)  — FIXED route
# ─────────────────────────────────────────────

@app.get("/products/browse")
def browse_products(
    keyword: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    brand: Optional[str] = Query(default=None),
    in_stock: Optional[bool] = Query(default=None),
    max_price: Optional[int] = Query(default=None),
    sort_by: str = Query(default="price"),
    order: str = Query(default="asc"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=3, ge=1),
):
    # 1. Filter
    result = filter_products_logic(products, category, brand, max_price, in_stock)
    if keyword is not None:
        kw = keyword.lower()
        result = [
            p for p in result
            if kw in p["name"].lower()
            or kw in p["brand"].lower()
            or kw in p["category"].lower()
        ]

    # 2. Sort
    valid_sort_fields = ["price", "name", "brand", "category"]
    if sort_by not in valid_sort_fields:
        raise HTTPException(status_code=400, detail=f"sort_by must be one of {valid_sort_fields}")
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="order must be 'asc' or 'desc'")
    result = sorted(result, key=lambda p: p[sort_by], reverse=(order == "desc"))

    # 3. Paginate
    total = len(result)
    total_pages = math.ceil(total / limit) if total > 0 else 1
    start = (page - 1) * limit
    paginated = result[start: start + limit]

    return {
        "filters_applied": {
            "keyword": keyword,
            "category": category,
            "brand": brand,
            "in_stock": in_stock,
            "max_price": max_price,
        },
        "sort_by": sort_by,
        "order": order,
        "page": page,
        "limit": limit,
        "total_matching": total,
        "total_pages": total_pages,
        "products": paginated,
    }


# ─────────────────────────────────────────────
#  Q3 — GET product by ID  (Day 1)  — VARIABLE route
# ─────────────────────────────────────────────

@app.get("/products/{product_id}")
def get_product_by_id(product_id: int):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product with id {product_id} not found")
    return product


# ─────────────────────────────────────────────
#  Q4 — GET all orders  (Day 1)
# ─────────────────────────────────────────────

@app.get("/orders")
def get_all_orders():
    return {"total": len(orders), "orders": orders}


# ─────────────────────────────────────────────
#  Q6 — Pydantic validation demo  (Day 2)
#  Q7 — Helper functions used in POST
#  Q8 — POST /orders  (Day 2 + Day 3)
#  Q9 — is_member discount extension
# ─────────────────────────────────────────────

@app.post("/orders", status_code=201)
def place_order(order_req: OrderRequest):
    global order_counter

    # find product
    product = find_product(order_req.product_id)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product {order_req.product_id} not found")

    # check stock
    if not product["in_stock"]:
        raise HTTPException(status_code=400, detail=f"'{product['name']}' is currently out of stock")

    # validate size
    if order_req.size not in product["sizes_available"]:
        raise HTTPException(
            status_code=400,
            detail=f"Size '{order_req.size}' not available. Available: {product['sizes_available']}",
        )

    # calculate total using helper
    pricing = calculate_total(product["price"], order_req.quantity, order_req.is_member)

    new_order = {
        "order_id": order_counter,
        "customer_name": order_req.customer_name,
        "product_id": product["id"],
        "product_name": product["name"],
        "brand": product["brand"],
        "size": order_req.size,
        "quantity": order_req.quantity,
        "delivery_address": order_req.delivery_address,
        "payment_method": order_req.payment_method,
        "is_member": order_req.is_member,
        "original_price": pricing["original_price"],
        "discount_applied": pricing["discount_applied"],
        "total_cost": pricing["final_price"],
        "status": "confirmed",
    }

    orders.append(new_order)
    order_counter += 1
    return {"message": "Order placed successfully", "order": new_order}


# ─────────────────────────────────────────────
#  Q11 — POST /products  (Day 4 CRUD)
# ─────────────────────────────────────────────

@app.post("/products", status_code=201)
def add_product(new_product: NewProduct):
    global product_counter
    # reject duplicate name+brand combo
    for p in products:
        if p["name"].lower() == new_product.name.lower() and p["brand"].lower() == new_product.brand.lower():
            raise HTTPException(
                status_code=400,
                detail=f"Product '{new_product.name}' by '{new_product.brand}' already exists",
            )
    product_dict = {"id": product_counter, **new_product.model_dump()}
    products.append(product_dict)
    product_counter += 1
    return {"message": "Product added successfully", "product": product_dict}


# ─────────────────────────────────────────────
#  Q12 — PUT /products/{id}  (Day 4 CRUD)
# ─────────────────────────────────────────────

@app.put("/products/{product_id}")
def update_product(
    product_id: int,
    price: Optional[int] = Query(default=None, gt=0),
    in_stock: Optional[bool] = Query(default=None),
):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

    if price is not None:
        product["price"] = price
    if in_stock is not None:
        product["in_stock"] = in_stock

    return {"message": "Product updated successfully", "product": product}


# ─────────────────────────────────────────────
#  Q13 — DELETE /products/{id}  (Day 4 CRUD)
# ─────────────────────────────────────────────

@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

    # business rule: cannot delete if any orders reference this product
    linked_orders = [o for o in orders if o["product_id"] == product_id]
    if linked_orders:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete '{product['name']}' — it has {len(linked_orders)} order(s) in history",
        )

    products.remove(product)
    return {"message": f"Product '{product['name']}' deleted successfully"}


# ─────────────────────────────────────────────
#  Q14 — Wishlist: add + view  (Day 5)
# ─────────────────────────────────────────────

@app.post("/wishlist/add")
def add_to_wishlist(
    customer_name: str = Query(..., min_length=2),
    product_id: int = Query(..., gt=0),
    size: str = Query(..., min_length=1),
):
    product = find_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found")

    if size not in product["sizes_available"]:
        raise HTTPException(
            status_code=400,
            detail=f"Size '{size}' not valid for this product. Available: {product['sizes_available']}",
        )

    # no duplicate for same customer + product + size
    for item in wishlist:
        if (
            item["customer_name"].lower() == customer_name.lower()
            and item["product_id"] == product_id
            and item["size"] == size
        ):
            raise HTTPException(status_code=400, detail="This item is already in your wishlist")

    wishlist_item = {
        "customer_name": customer_name,
        "product_id": product_id,
        "product_name": product["name"],
        "brand": product["brand"],
        "size": size,
        "price": product["price"],
    }
    wishlist.append(wishlist_item)
    return {"message": "Added to wishlist", "item": wishlist_item}


@app.get("/wishlist")
def get_wishlist():
    total_value = sum(item["price"] for item in wishlist)
    return {
        "total_items": len(wishlist),
        "total_wishlist_value": total_value,
        "wishlist": wishlist,
    }


# ─────────────────────────────────────────────
#  Q15 — Wishlist: remove + order-all  (Day 5)
# ─────────────────────────────────────────────

@app.delete("/wishlist/remove")
def remove_from_wishlist(
    customer_name: str = Query(..., min_length=2),
    product_id: int = Query(..., gt=0),
):
    items_to_remove = [
        item for item in wishlist
        if item["customer_name"].lower() == customer_name.lower()
        and item["product_id"] == product_id
    ]
    if not items_to_remove:
        raise HTTPException(status_code=404, detail="Wishlist item not found for this customer and product")

    for item in items_to_remove:
        wishlist.remove(item)

    return {"message": f"Removed {len(items_to_remove)} item(s) from wishlist"}


@app.post("/wishlist/order-all", status_code=201)
def order_all_from_wishlist(request: WishlistOrderAllRequest):
    global order_counter

    customer_items = [
        item for item in wishlist
        if item["customer_name"].lower() == request.customer_name.lower()
    ]

    if not customer_items:
        raise HTTPException(
            status_code=404,
            detail=f"No wishlist items found for customer '{request.customer_name}'",
        )

    placed_orders = []
    grand_total = 0

    for item in customer_items:
        product = find_product(item["product_id"])
        if not product or not product["in_stock"]:
            continue  # skip out-of-stock items silently

        pricing = calculate_total(product["price"], 1, False)
        new_order = {
            "order_id": order_counter,
            "customer_name": request.customer_name,
            "product_id": product["id"],
            "product_name": product["name"],
            "brand": product["brand"],
            "size": item["size"],
            "quantity": 1,
            "delivery_address": request.delivery_address,
            "payment_method": "card",
            "is_member": False,
            "original_price": pricing["original_price"],
            "discount_applied": pricing["discount_applied"],
            "total_cost": pricing["final_price"],
            "status": "confirmed",
        }
        orders.append(new_order)
        placed_orders.append(new_order)
        grand_total += new_order["total_cost"]
        order_counter += 1

    # clear wishlist entries for this customer
    for item in customer_items:
        if item in wishlist:
            wishlist.remove(item)

    return {
        "message": f"All wishlist items ordered for '{request.customer_name}'",
        "total_orders_placed": len(placed_orders),
        "grand_total": grand_total,
        "orders": placed_orders,
    }


# ─────────────────────────────────────────────
#  Q19 — Orders: search / sort / page  (Day 6)
#  All fixed routes must appear before any /{id} route
# ─────────────────────────────────────────────

@app.get("/orders/search")
def search_orders(customer_name: str = Query(..., min_length=1)):
    kw = customer_name.lower()
    matches = [o for o in orders if kw in o["customer_name"].lower()]
    if not matches:
        return {"message": f"No orders found for '{customer_name}'", "total_found": 0, "orders": []}
    return {"total_found": len(matches), "orders": matches}


@app.get("/orders/sort")
def sort_orders(
    sort_by: str = Query(default="total_cost", description="total_cost | quantity"),
    order: str = Query(default="asc", description="asc | desc"),
):
    valid_fields = ["total_cost", "quantity"]
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"sort_by must be one of {valid_fields}")
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="order must be 'asc' or 'desc'")
    reverse = order == "desc"
    sorted_list = sorted(orders, key=lambda o: o[sort_by], reverse=reverse)
    return {
        "sort_by": sort_by,
        "order": order,
        "total": len(sorted_list),
        "orders": sorted_list,
    }


@app.get("/orders/page")
def paginate_orders(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=3, ge=1),
):
    total = len(orders)
    total_pages = math.ceil(total / limit) if total > 0 else 1
    start = (page - 1) * limit
    paginated = orders[start: start + limit]
    return {
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "orders": paginated,
    }