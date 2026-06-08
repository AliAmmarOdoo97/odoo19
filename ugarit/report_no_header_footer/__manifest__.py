{
    "name": "Reports Without Header/Footer",
    "version": "19.0.1.0.0",
    "category": "Reporting",
    "summary": "Remove external header/footer from Sale Order and Invoice reports",
    "description": """
Reports Without Header/Footer
=============================

- Inherits the standard Sale Order and Invoice PDF reports.
- Replaces the default external layout (header/footer) with a minimal layout.
""",
    "author": "Custom",
    "depends": ["sale", "account", "web"],
    "data": [
        "report/report_templates.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "license": "LGPL-3",
}


