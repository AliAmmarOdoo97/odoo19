# -*- coding: utf-8 -*-
{
    'name': "Customize Flexo",

    'summary': """Customize Flexo""",

    'description': """
        Customize Flexo 
    """,

    'author': "SMARTR Teknoloji",
    'website': "info@smartr.dev",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/14.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Tools',
    'version': '19.0.1.0.0',

    # any module necessary for this one to work correctly
    'depends': ['contacts_enterprise', 'sale_project_stock', 'sale_purchase', 'hr_timesheet', 'documents_project',
                'project_checklist', 'stock_picking_batch_project', 'account_payment', 'account_reports'],
    'assets': {
        'web.assets_frontend': [
            'customize_flexo/static/src/css/quotation.css',
            'customize_flexo/static/src/js/account_statements_report.js',
            'customize_flexo/static/src/js/quotation.js',
        ],
        'web.report_assets_common': [
            'customize_flexo/static/src/css/sticker_report.css',
        ],
    },
    # always loaded
    'installable': True,
    'data': [
        'data/ir_cron.xml',
        'data/mail_template_data.xml',
        'data/partner_ledger.xml',
        'data/partner_ledger_without_currency.xml',
        'data/sub_customer_ledger.xml',
        'data/sale_order_colors_data.xml',
        'security/security.xml',
        'security/ir.model.access.csv',
        'report/report_job_invoice.xml',
        'views/sticker_report.xml',
        'views/reports.xml',
        'wizard/add_service_sale_task_views.xml',
        'wizard/change_product_variant_sale_task_views.xml',
        'views/report_invoice.xml',
        'views/account_move_views.xml',
        'views/account_payment_views.xml',
        'views/displacement_value_views.xml',
        'views/cylinder_views.xml',
        'views/delivery_carrier_views.xml',
        'views/anilox_views.xml',
        'views/machine_views.xml',
        'views/purchase_order_views.xml',
        'views/res_company_views.xml',
        'views/res_partner_views.xml',
        'views/res_users_views.xml',
        'views/sale_order_views.xml',
        'views/product_views.xml',
        'views/project_checklist_views.xml',
        'views/project_views.xml',
        'views/task_documents_action.xml',
        'views/task_views.xml',
        'views/product_attribute_views.xml',
        'views/portal_tasks_list_flexo.xml',
        'views/portal_templates.xml',
        'views/documents_folder_views.xml',
        'views/documents_views.xml',
        'views/stock_picking_views.xml',
        'views/stock_move_views.xml',
        'views/stock_move_line_views.xml',
        'views/stock_picking_batch_views.xml',
        'views/stock_warehouse_views.xml',
        'views/task_type_views.xml',
        'views/account_report_actions.xml',
        'views/menus.xml',
        'views/res_country_views.xml',
        'views/template_report.xml',
        'views/report.xml',
    ]
}
