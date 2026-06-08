# -*- coding: utf-8 -*-
{
    "name": "Website Enhancement",
    "summary": "Website Enhancement",
    "description": "Portal home, task stage tabs, website search, and print actions.",
    "author": "Mohab Ahmed Hamed",
    "website": "info@smartr.dev",
    "category": "Tools",
    "version": "19.0.1.0.0",
    "depends": [
        "website",
        "image_in_pdf_report",
        "project",
        "customize_flexo",
        "stock_picking_batch",
        "account",
    ],
    "pre_init_hook": "pre_init_hook",
    "post_init_hook": "post_init_hook",
    "assets": {
        "web.assets_frontend": [
            "website_enhancement/static/src/css/portal.css",
            "website_enhancement/static/src/js/portal_search_panel.js",
        ],
    },
    "data": [
        "security/ir.model.access.csv",
        "views/project_task_stage.xml",
        "views/portal.xml",
    ],
    "installable": True,
    "license": "LGPL-3",
}
