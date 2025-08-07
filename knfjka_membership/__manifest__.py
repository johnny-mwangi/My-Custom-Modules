{
    "name": "knfjka_memebership",
    "version": "17.0.1.0.1",
    "license": "LGPL-3",
    "summary": "Adds Functionality to the contacts module",
    "author": "Geronimo",
    "website": "https://techverse.co.ke",
    "depends": ["base",
                'mail', 'contacts',
                ],
    "data": [
        # "security/ir.model.access.csv",
        "views/membership.xml",
        "views/menuites.xml",

    ],
    "installable": True,
    "application": True,
}
