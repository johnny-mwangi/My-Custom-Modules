{
    'name': "Design & Development",

    'summary': """
       D&D Process
       """,

    'description': """
        Design & Development
    """,
    'version': '0.1',

    'author': "Nationwide IT",

    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'depends': [
        'mail', 'hr'
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/approval_group.xml',
        'data/ir_sequence_data.xml',
        'data/mail_template.xml',
        'views/actions.xml',
        'views/menus.xml',
        'views/dnd_kanban.xml',
        'views/dnd_form.xml',
        'views/dnd_full_form.xml',
        'views/rejection_reason.xml',
        'views/logs.xml',
        'views/3d_wizard.xml',
        'views/cam_checklist.xml',
        'views/validation_verification.xml',
        'views/approval_wizard.xml',
        'views/log_in_dnd.xml',
        'views/reports.xml',
    ]
}
