{
    'name': 'Canteen',
    'summary': 'Nationwide Canteen Lunch Program',
    'author': 'Nationwide IT',
    'website': 'nationwidegroup.co.ke',
    'data': [
        'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menus.xml',
        'views/scanner_form.xml',
        'views/lunch_log.xml',
        'views/bar_code_pdf.xml',
        'views/canteen_pin.xml',
        'views/report.xml',
    ],
    'depends': ['hr', 'mail',
                ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'multicompany': True,
    'license': 'LGPL-3',

}
