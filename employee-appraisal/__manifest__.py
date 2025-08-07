{
    'name': 'Performance Appraisal',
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
        'views/menu.xml',
        'views/login.xml',
        'views/appraisal_history.xml',
        'views/probation_evaluation.xml',
        'data/mail_template.xml',
        'data/appraisal_pdf.xml',
        'data/cron.xml',
    ],
    'depends': [
        'hr_expense',
        'mail',

    ]
}
