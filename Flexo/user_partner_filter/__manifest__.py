{
    "name": "User Partner Country/Tag Filter",
    "version": "19.0.1.0.0",
    "summary": "Limit partners a user can see by selected countries and tags",
    "description": "Extends users with allowed countries and tags, and restricts visible partners accordingly.",
    "author": "SmartWare Technologies",
    "website": "https://www.smartware.tech",
    "category": "Extra Tools",
    "depends": ["base"],
    "data": [
        "security/partner_rule.xml",
        "views/res_users_views.xml",
    ],
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
