{
    "name": "Sale BoM Main & Cost",
    "version": "19.0.1.0.0",
    "author": "Custom",
    "license": "LGPL-3",
    "category": "Sales",
    "summary": "Add main BoM selection and BoM cost on sale order lines.",
    "depends": ["sale_mrp", "fleet"],
    "data": [
        "views/product_template_views.xml",
        "views/sale_order_line_view.xml",
        "views/mrp_bom_views.xml",
    ],
    "installable": True,
    "application": False,
}

