{
    "name": "Import Tracking",
    "version": "17.0.1.0.1",
    "category": "Inventory, Logistic, Storage",
    "license": "AGPL-3",
    "summary": "Import Tracking",
    "author": "John Nationwide IT",
    "depends": ["base", "hr", 'purchase'],
    "installable": True,
    'application': True,
    'data': [
        'security/ir.model.access.csv',
        'views/actions.xml',
        'views/menuitem.xml',
        'views/import_tracking.xml',
        'views/platform.xml',
        'views/import_kanban.xml',
        'views/approval_wizard.xml',
        'data/sequence.xml',
        'data/mail_template.xml',
        'data/import_tracking_stages.xml',
        'data/ir_cron.xml',
    ]
}
