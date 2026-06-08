{
    "name": "Sale Delivery Amount Limit Alert",
    "version": "19.0.1.0.0",
    "author": "Custom",
    "license": "LGPL-3",
    "category": "Sales",
    "summary": "Warn on low SO amounts and suggest adding delivery.",
    "depends": ["sale_management", "delivery"],
    "data": [
        "security/ir.model.access.csv",
        "views/res_config_settings_views.xml",
        "views/choose_delivery_carrier_views.xml",
        "wizard/sale_delivery_limit_warning_views.xml",
    ],
    "installable": True,
    "application": False,
}
