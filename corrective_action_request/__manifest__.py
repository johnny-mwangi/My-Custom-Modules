{
    'name': "Corrective Action",

    'summary': """
       Raise and manage corrective actions
       """,

    'description': """
        Corrective actions manager(Nationwide Electrical)
    """,
    "license": "LGPL-3",
    'version': "17.0.1.0.1",

    'author': "Nationwide IT",
    'website': "https://https://odoo.neiltd.co.ke",

    'installable': True,
    'application': True,
    'auto_install': False,
    'depends': [
        'base',
        'hr',
        'mail'
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/cron_data.xml',
        'data/data.xml',
        'wizard/corrective_wizard.xml',
        'wizard/actions.xml',
        'views/actions.xml',
        'views/menus.xml',
        'wizard/menus.xml',
        'views/template.xml',
        'views/corrective.xml'
    ]
}
