# -*- coding: utf-8 -*-
{
    'name': 'Always Show Quantity Update Button',
    'version': '19.0.1.0.0',
    'category': 'Inventory',
    'summary': 'Make the quantity update button always visible for all users',
    'description': """
        This module makes the 'Update Quantity' button always visible for all products
        regardless of user permissions or product tracking settings.
    """,
    'author': 'Custom',
    'depends': ['stock'],
    'data': [
        'views/product_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}

