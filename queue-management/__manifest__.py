{
    'name': 'Queue Management System',
    'author': 'John Mwangi',
    'summary': 'Odoo 17 Queue Management System',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'data': [
        # 'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menus.xml',
        'views/qeueue_manager.xml',
        'views/sequence.xml',
        'security/ir.model.access.csv',
    ],
    'depends': [
        'hr',

    ]

}
