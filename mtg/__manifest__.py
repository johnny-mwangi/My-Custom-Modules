{
    'name': 'Material Gate Pass AOB',
    'author': 'Nationwide IT',
    'summary': 'Odoo 14 Development',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'data': [
        'views/menu.xml',
        'views/gatepass.xml',
        'views/gatepass_pdf.xml',
        'views/material.xml',
        'security/ir.model.access.csv',
        'views/mail_template.xml',
    ],
    'depends': [
        'hr',
        'base',
        'sale',
        'web',
        'uom',
        'purchase',

    ]

}
