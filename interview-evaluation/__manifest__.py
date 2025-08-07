{
    'name': 'Interview Evaluation',

    'author': 'Nationwide IT',
    'data': [
        'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menu.xml',
        'views/interview_evaluation.xml',
        'views/login_interview.xml',
        'views/recruitment_inheritance.xml',
        'views/mail_template.xml',
        'views/wizards.xml',
        'views/cron_job.xml',

    ],
    'depends': ['hr_recruitment', 'mail',
                ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',

}
