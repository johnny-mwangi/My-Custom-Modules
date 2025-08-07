{
    'name': 'Logistics',
    'license': 'LGPL-3',
    'author': 'Nationwide IT',
    'website': 'nationwidegroup.co.ke',
    'data': [
        'views/actions.xml',
        'views/logistics_menu.xml',
        'views/email_template.xml',
        'views/model_definition.xml',
        'views/logistics_request.xml',
        'views/logistics_scheduling.xml',
        'views/crons.xml',
        'views/requestor_email.xml',
        'reports/report_actions.xml',
        'reports/logistics_scheduling_reports.xml',
        'security/ir.model.access.csv'
    ],
    'depends': ['stock',
                'hr',
                'product',
                'fleet',
                'sale'],
    # 'css': [
    #     'style.css'
    # ],
    'installable': True,
    'application': True,
    'auto_install': False

}
