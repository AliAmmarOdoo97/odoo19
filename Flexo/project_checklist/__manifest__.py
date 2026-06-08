# -*- coding: utf-8 -*-
{
    'name': "Project CheckList",

    'summary': """Project CheckList""",

    'description': """
        Project CheckList
    """,

    'author': "SMARTR Teknoloji",
    'website': "info@smartr.dev",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/14.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Services/Project',
    'version': '19.0.1.0.0',

    # any module necessary for this one to work correctly
    'depends': ['sale_project', 'documents_project'],

    'assets': {
        'web.assets_frontend': [
            'project_checklist/static/src/js/reject_reason_task.js'
        ]
    },

    # always loaded
    'data': [
        'data/ir_cron.xml',
        'security/security.xml',
        'security/ir.model.access.csv',
        'wizard/reject_reason_task_views.xml',
        'views/project_checklist_views.xml',
        'views/project_views.xml',
        'views/task_type_views.xml',
        'views/task_views.xml',
        'views/documents_facet_views.xml',
        'views/documents_views.xml',
        'views/templates.xml',
        'views/menus.xml'
    ],
    'installable': True,
}
