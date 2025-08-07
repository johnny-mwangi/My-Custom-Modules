{
    'name': 'IT Projects',
    'author': 'Nationwide IT',
    'summary': 'IT Project Management',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'multicompany': True,
    'data': [
        'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menus.xml',
        'views/it_projects.xml',
        'views/wizards.xml',
        'views/mail_template.xml',
        'views/cron.xml',
        'views/maintenance_stages.xml',
    ],
    'depends': [
        'hr',
        'mail',
    ],
}
