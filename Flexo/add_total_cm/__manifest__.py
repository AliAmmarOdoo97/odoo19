{
    'name': 'add total cm',
    'version': '19.0.1.0.0',
    'summary': 'add new field named is total_cm to sale order and invoice',
    'description': 'This module allows you to associate alternative products with sale orders and calculate delivered and invoiced quantities based on the alternative product.',
    'author': 'SMARTR Teknoloji',
    'support': 'info@smartr.dev',
    'website': 'www.smartr.dev',
    'category': 'Sales',
    'depends': ['base','account','sale'],
    'data': [
        'views/add_total_cm_sale.xml',
        'views/add_total_cm_invoice.xml',
        'views/add_total_cm_purchase.xml',
    ],
    'installable': True,
    'auto_install': False,
}