{
    "name": "Vendor Complaint Form",
    "version": "17.0.1.0.1",
    "license": "LGPL-3",
    "summary": "Will give user a chance to raise a vendor complaint from a specified operation type",
    "author": "Nationwide IT",
    "website": "https://nationwide.co.ke",
    "depends": ["stock",
                'mail',

                ],
    "data": [
        "security/ir.model.access.csv",
        "views/reference_sequence.xml",
        "views/vendor_complaint.xml",
        "views/mail_template.xml"
    ],
    "installable": True,
}
