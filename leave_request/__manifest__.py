{
    'name': 'Leave Request',

    'author': 'Nationwide IT',
    'website': 'nationwidegroup.co.ke',
    'data': [
        'security/ir.model.access.csv',
        'views/leave_actions.xml',
        'views/leave_menus.xml',
        'views/leave_request.xml',
        'views/mail_template.xml',
        'security/approval_group.xml',
        'views/sequence.xml',

    ],
    'depends': ['hr_holidays', 'mail', 'hr'
                ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',

}
