{
    'name': 'Employee Notifications',
    'author': 'Nationwide IT',
    "version": "17.0.1.0.1",
    'summary': 'This app will handle employee notifications',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'data': [
        'security/ir.model.access.csv',
        'views/action.xml',
        'views/menu.xml',

    ],
    'depends': [
        'hr',

    ],
}
