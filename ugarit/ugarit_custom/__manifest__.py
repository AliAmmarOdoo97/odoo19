{
    "name": "Ugarit Custom",
    "version": "19.0.1.0.0",
    "category": "Manufacturing",
    "summary": "Custom production UoM behavior and inventory settings",
    "description": """
Ugarit Custom
=============

- Adds a Production UoM on products (template level, shared by variants).
- Uses this Production UoM on BoM component lines and manufacturing components when defined.
- Adds a configurable Many2many of products on Inventory settings.
""",
    "author": "Custom",
    "depends": ["stock", "mrp", "product"],
    "data": [
        "views/product_views.xml",
        "views/res_config_settings_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "license": "LGPL-3",
}


