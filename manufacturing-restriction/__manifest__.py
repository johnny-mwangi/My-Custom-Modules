{
    'name': 'Validation Restriction',
    'author': 'Nationwide IT Assistant',
    'summary': 'Odoo 14 Development',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'multi_company': True,
    'data': [
        'security/ir.model.access.csv',
        'views/validation.xml'
    ],
    'depends': [
        'stock',
    ],

}
