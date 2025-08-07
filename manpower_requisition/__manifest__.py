{
    "name": "Manpower Requisition, Employee On & Off Boarding",
    "version": "17.0.1.0.1",
    "license": "LGPL-3",
    "summary": "Manpower requisition, Employee On & Off Boarding Application",
    "author": "John Mwangi",
    "website": "https://odoo.neiltd.com",
    "depends": [
        'hr',
        'mail',
        'hr_recruitment',
    ],
    "data": [
        'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menus.xml',
        'views/manpower_requisition.xml',
        'views/wizard.xml',
        'data/sequence.xml',
        'data/mail_template.xml',
    ],
    "installable": True,
    "application": True,
}
