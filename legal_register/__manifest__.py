{
    'name': "legal-register",

    'summary': """
       Manage all official certificates & permits
       """,

    'description': """
        Legal register documents
    """,
    'category': 'Administration',
    'version': '0.1',

    'author': "Nationwide IT",
    'website': "https://https://odoo.nationwidegroup.co.ke",

    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
    'depends': [
        'base',
        'hr'
    ],
    'data': [
        'security/ir.model.access.csv',

        'wizard/requirement_wizard.xml',

        'views/authorities.xml',
        'views/certificates.xml',
        'views/requirements.xml',
        'views/reminder_template.xml',
        'data/cron_data.xml'

    ]
}
# 'views/model_definitions.xml',
