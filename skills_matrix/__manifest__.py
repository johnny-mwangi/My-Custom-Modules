{
    'name': 'Skills Matrix',
    'author': 'Nationwide IT',
    'summary': 'Skills Matrix Department',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'data': [
        'security/ir.model.access.csv',
        'views/skill_matrix.xml',
        'views/menu.xml',

    ],
    'depends': [
        'hr_skills',
        'hr',

    ],
}
