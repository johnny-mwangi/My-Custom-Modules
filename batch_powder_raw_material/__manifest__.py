{
    "name": "Batch Powder Raw Material",
    "version": "17.0.1.0.1",
    "category": "Inventory",
    "license": "AGPL-3",
    "summary": "Batch powder raw material that will generate the weighing form",
    "author": "John Nationwide IT",
    "depends": ["mrp"],
    "installable": True,
    'application': True,
    'data': [
        'views/actions.xml',
        'views/menu.xml',
        'views/batch_raw_material.xml',
        'security/ir.model.access.csv',
        'data/automated_action.xml',
    ]
}
