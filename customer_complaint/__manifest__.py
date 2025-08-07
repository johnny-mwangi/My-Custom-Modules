{
    'name': 'Customer Complaint',
    'license': 'LGPL-3',
    'author': 'Nationwide IT',
    'website': 'nationwidegroup.co.ke',
    'data': [
        'views/customer_complaint.xml',
        'views/actions.xml',
        'views/menus.xml',
        'views/customer_complaint_view.xml',
        'views/customer_complaint_email.xml',
        'views/complaint_escalation_email.xml',
        'views/escalation_cron.xml',
        'views/automated_action.xml',
        'security/ir.model.access.csv'
    ],
    'depends': ['survey', 'hr', 'product', 'stock', 'base_automation'
                ],
    'installable': True,
    'application': True,
    'auto_install': False
}
