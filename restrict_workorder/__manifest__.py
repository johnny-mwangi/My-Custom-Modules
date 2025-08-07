{
    "name": "Restrict Work Order ProMax",
    "version": "17.0.1.0.1",
    "category": "Inventory, Logistic, Storage",
    "license": "AGPL-3",
    "summary": "Make sssssure work ",
    "author": "John Nationwide IT",
    "depends": ["stock", "mrp"],
    "installable": True,
    'application': True,
    'data':[
        'views/stock_move_line.xml',
        'views/mrp_production.xml',
        'views/toggle_button.xml'
    ]
}
