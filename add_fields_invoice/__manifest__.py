{
    'name': "Add Fields Invoice",
    'summary': "Accounting Updates That Allow More Details Of The Parson Correcting A Product",
    'description': """Update Accounting""",
    'author': 'Nationwide IT.',
    'support': 'info@neiltd.com',
    'version': '14.0',
    'license': 'LGPL-3',
    'depends': ['sale', 'product'],
    'data': [
        'views/accounting_addons.xml',
        'views/report_update.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
}