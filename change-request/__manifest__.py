{
    'name': 'Change Request',
    'author': 'Nationwide IT',
    'summary': 'Change Request',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'data': [
        'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menu_items.xml',
        'views/search_filters.xml',
        'views/change_request.xml',
        'views/history.xml',
        'views/mail_template.xml',

    ],
    'depends': [
        'hr',
        'mail',
        'hr_expense',
    ],
    'images': ['static/description/icon.png'],
}
