{
    'name': 'Training & Meeting Attendance',

    'author': 'Nationwide IT',
    'summary': 'The Application will allow multiple people to a meeting and sign on attendance',
    'license': 'LGPL-3',
    'website': 'nationwidegroup.co.ke',
    'data': [
        'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menus.xml',
        'views/training_main.xml',
        'views/agenda_deliberation.xml',
        'data/mail_template_training.xml',
        'data/reports.xml',
        'data/meeting_report.xml',
        'data/minutes_of_meeting.xml',
        'data/sequences.xml',
        'views/signature_views.xml',
        'views/take_minutes.xml',
    ],
    'depends': ['hr', 'mail', 'base', 'stock',
                ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'multicompany': True,

}
