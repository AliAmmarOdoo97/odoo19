# -*- coding: utf-8 -*-
{
    'name': "Partner Ledger Currency Report",

    'summary': """Partner Ledger Currency""",

    'description': """
        Partner Ledger Currency
    """,

    'author': "SMARTR Teknoloji",
    'website': "info@smartr.dev",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/14.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Accounting/Accounting',
    'version': '19.0.1.0.0',

    # any module necessary for this one to work correctly
    'depends': ['customize_flexo', 'account_reports'],
    'assets': {
        'web.assets_backend': [
            'partner_ledger_currency_report/static/src/js/account_reports.js'
        ]
    },
    # always loaded
    'data': [
        'views/report_templates.xml',
        'views/account_report_actions.xml',
        'views/account_report_views.xml',
        'views/account_move_views.xml',
        'views/res_partner_views.xml',
        'views/menus.xml'
    ],
    'installable': True,
}
