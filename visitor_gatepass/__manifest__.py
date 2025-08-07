{
    'name': 'Visitor Gatepass',
    'license': 'LGPL-3',
    'author': 'Nationwide IT',
    'website': 'nationwidegroup.co.ke',
    'data': [
        'views/actions.xml',
        'views/visitor_gatepass_menus.xml',

        'views/visitor_view.xml',
        'views/visitor_db_view.xml',
        'views/visitor_gatepass_wizard_view.xml',
        'views/visitor_gatepass_email.xml',
        # 'views/visitor_gatepass_server_action.xml',
        'security/ir.model.access.csv'
    ],
    'depends': [
        'hr'],

    'installable': True,
    'application': True,
    'auto_install': False

}
