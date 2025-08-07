{
    'name': 'Personal Protective Equipment Management',
    'author': 'Nationwide IT',
    'summary': 'PPE Management Application',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'data': [
        'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menus.xml',
        'views/mail_hr.xml',
        'views/ppe_issuance_form.xml',
        'views/transfer_inheritance.xml',
        'views/serial_number_sequence.xml',
        'views/operation_type.xml',
        'views/admins_ppe.xml',

    ],
    'depends': [
        'mail',
        'hr',
        'hr_expense',
        'uom',
        'base',
        'portal',
        'utm',
        'sale_management',
        'purchase', 'stock', 'sale_stock',
        'purchase_stock'
    ]
}
