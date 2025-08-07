{
    'name': 'Graphic Design',
    'author': 'Nationwide IT',
    'license': 'LGPL-3',
    'data': [
        'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menus.xml',
        'views/graphic_design.xml',
        'views/sequence.xml',
        'views/wizards.xml',
        'views/mail_template.xml',

    ],
    'depends': [
        'hr',
        'mail',
    ],
    'installable': True,
    'application': True,
    'auto_install': False

}
