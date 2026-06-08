# -*- coding: utf-8 -*-
{
    "name": "Inventory - Project",
    "summary": "Task generation from transfers",
    "description": "Create project tasks from delivery order transfers and sync task stages on validate/cancel.",
    "author": "SMARTR Teknoloji",
    "website": "info@smartr.dev",
    "category": "Supply Chain/Inventory",
    "version": "19.0.1.0.0",
    "depends": ["stock", "project"],
    "data": [
        "views/product_template_views.xml",
        "views/stock_picking_views.xml",
        "views/task_views.xml",
    ],
    "installable": True,
    "license": "LGPL-3",
}
