{
    'name': 'POS Loss Prevention & Staff Control',
    'version': '19.0.1.0.0',
    'category': 'Point of Sale',
    'summary': 'Prevent internal theft, misuse, and human error in Odoo POS by controlling staff actions',
    'description': """
POS Loss Prevention & Staff Control (Retail Gold)
==================================================

Prevent internal theft, misuse, and human error in Odoo POS by controlling staff actions, 
tracking risky operations, and alerting managers in real time.

Features:
---------
* Role-Based POS Permissions
  - Discount Control: Control max discount % per role
  - Block/Allow manual discounts per role
  - Real-time validation and denial popups
    """,
    'author': 'Your Company',
    'website': 'https://www.yourcompany.com',
    'license': 'LGPL-3',
    'depends': [
        'point_of_sale',
        'pos_discount',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/pos_config_views.xml',
    ],
    'assets': {
        'point_of_sale.assets': [
            'pos_loss_prevention/static/src/app/**/*.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}

