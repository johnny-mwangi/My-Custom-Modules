{
    "name": "NPSL Invoicing",
    "version": "17.0.1.0.1",
    "license": "LGPL-3",
    "summary": "Add approval for NPSL invoicing",
    "author": "Nationwide IT",
    "website": "https://odoo.neiltd.co.ke",
    "depends": ["account"],
    "data": [
        'security/ir.model.access.csv',
        "views/invoicing_adjustment.xml",
        "views/signature_in_report.xml",
        "views/mail_template.xml",
    ],
    "installable": True,
    'application': True,
    'auto_install': False,
}
