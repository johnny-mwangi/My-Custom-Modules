{
    'name': 'Location Rates',

    'author': 'Peter Kamere',
    'data': [
        'security/ir.model.access.csv',
        'views/location_rate.xml',
        'views/location_rates_tree_view.xml',
        'views/bills.xml',
    ],
    'depends': ['account', 'product'],
    'installable': True,
    'application': False,
    'auto_install': False

}
