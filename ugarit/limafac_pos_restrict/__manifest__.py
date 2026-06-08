{
    'name': 'POS Restriction for User',
    'version': '18.0.1.0.0',
    'category': 'Point of Sale',
    'author': 'LimaFac',
    'license': 'OPL-1',
    'summary': 'Restrict POS visibility per user',
    'depends': [
        'point_of_sale',
    ],
    'data': [
        'security/pos_user_restrict_security.xml',
        'views/res_users_views.xml',
    ],
    'application': False,
    'images': ['static/description/icon.png'],
    'installable': True,
    'auto_install': False,
}
