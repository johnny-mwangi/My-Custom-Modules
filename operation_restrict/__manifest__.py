{
    'name': 'Operation Restriction',
    'author': 'Nationwide IT',
    'summary': 'Transfer Creation Restriction',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'data': [
        'views/stock_inheritance.xml',
    ],
    'depends': [
        'hr',
        'mail',
        'base',
        'stock',
    ],
}
