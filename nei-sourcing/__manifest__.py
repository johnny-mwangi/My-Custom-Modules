{
    'name': 'Nationwide Sourcing',
    'author': 'Nationwide IT',
    'summary': 'Item sourcing And Procurement',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'data': [
        'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menus.xml',
        'views/sequence.xml',
        'views/sourcing.xml',
        'views/mail_template.xml',
        'views/remarks_wizard.xml',

    ],
    'depends': [
        'mail',

    ],
    'images': ['static/description/banner.png'],
}
