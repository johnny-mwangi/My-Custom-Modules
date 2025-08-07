{
    'name': 'Petty Cash & Travel Requests',
    'author': 'Nationwide IT',
    'summary': 'Odoo 14 Development',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'multi_company': True,
    'data': [
        'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menus.xml',
        'views/search_filter.xml',
        'views/petty.xml',
        'views/mail_hod.xml',
        'views/mail_hr.xml',
        'views/mail_md.xml',
        'views/finance_mail.xml',

    ],
    'depends': [
        'hr_expense',
        'mail',

    ],
    'images': ['static/description/icon.png'],

}
