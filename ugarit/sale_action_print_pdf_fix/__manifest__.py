{
    "name": "Account Move Action Print PDF Fix",
    "version": "19.0.1.7.0",
    "author": "Custom",
    "license": "LGPL-3",
    "category": "Accounting",
    "summary": "Fix invoice Print button and UAE invoice report rendering.",
    "depends": ["account", "l10n_gcc_invoice", "l10n_ae"],
    "data": [
        "data/report_views.xml",
        "report/report_templates.xml",
    ],
    "installable": True,
    "application": False,
}
