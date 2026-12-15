# constants/product_fields.py

PRODUCT_FIELDS = {
    "id": {
        "type": int,
        "editable": False,
        "required": True,
    },
    "sku": {
    "type": str,
    "editable": False,
    "required": True,
    },
    "name": {
        "type": str,
        "editable": True,
        "required": True,
    },
    "price": {
        "type": int,
        "editable": True,
        "min_value": 0,
        "required": True,
    },
    "quantity": {
        "type": int,
        "editable": True,
        "min_value": 0,
        "required": True,
    },
    "category_id": {
        "type": int,
        "editable": True,
        "required": False,
        "allow_null": True,
    },
}

EDITABLE_PRODUCT_FIELDS = [
    field
    for field, config in PRODUCT_FIELDS.items()
    if config["editable"]
]

NON_EDITABLE_PRODUCT_FIELDS = [
    field
    for field, config in PRODUCT_FIELDS.items()
    if not config["editable"]
]

