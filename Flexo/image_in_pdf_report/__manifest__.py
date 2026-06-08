# -*- coding: utf-8 -*-
{
    'name': "Flexo image in pdf",

    'summary': """Flexo image in pdf""",

    'description': """
        Flexo image in pdf
    """,

    'author': "SMARTR Teknoloji",
    'website': "info@smartr.dev",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/14.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Tools',
    'version': '19.0.1.0.0',

    # any module necessary for this one to work correctly
    'depends': ['customize_flexo', 'documents'],

    # always loaded
    'data': [
        'views/documents_folder_views.xml',
        'views/demo_image_pdf.xml',
        'views/portal_templates.xml',
        'views/inherit_task_view.xml'
    ],
    'installable': True,
}
