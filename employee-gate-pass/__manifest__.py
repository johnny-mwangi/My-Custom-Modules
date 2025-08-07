{
    'name': 'Employee Gate Pass',
    'version': '17.0',
    'summary': 'Module to manage employee gate passes',
    'description': """
        This module allows for the management of employee gate passes,
        including tracking employee details, departure times, and purposes.
    """,
    'author': 'Nationwide IT',
    'depends': ['base', 'hr', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'views/employee_gate_pass.xml',
        'views/actions.xml',
        'views/wizard.xml',
        'views/menuitems.xml',
        'views/mail_template.xml',
        'views/sequence.xml',

    ],
    'demo': [],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
