# -*- coding: utf-8 -*-
{
    'name': "Warehouse Management: Batch Transfer - Project",

    'summary': """Task Generation from Batch Transfers""",

    'description': """
        Allows to create task from Batch Transfers
    """,

    'author': "SMARTR Teknoloji",
    'website': "info@smartr.dev",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/14.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Hidden',
    'version': '19.0.1.0.0',

    # any module necessary for this one to work correctly
    'depends': ['stock_picking_batch'],

    # always loaded
    'installable': True,
    'data': [
        'views/stock_picking_type_views.xml',
        'views/stock_picking_batch_views.xml',
        'views/task_views.xml'
    ]
}
