{
    'name': 'Boardroom Booking',
    # 'version': '17.0.1.0.0',  # Specify a version number
    'author': 'Nationwide IT',
    'summary': 'Odoo 14 Development',
    'license': 'LGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
    'data': [
        'views/booking.xml',
        'views/mail_template.xml',
        'views/approval_mail.xml',
        'views/reject_mail.xml',
        'views/mail_it.xml',
        'security/ir.model.access.csv',
    ],
    'depends': [
        'hr',
    ],
    'description': """
        This module manages boardroom bookings in Odoo.
        Add a brief description of what your module does.
    """,
    'category': 'HR/Boardroom Booking',  # Categorize your module
    'demo': [],  # Include demo data files if needed
    'images': [],  # Add images or screenshots of your module
    'qweb': [],  # Include QWeb templates if needed
    'application': True,  # Set to True if this is an application module
    'sequence': 10,  # Specify the sequence/order of loading if necessary
}
