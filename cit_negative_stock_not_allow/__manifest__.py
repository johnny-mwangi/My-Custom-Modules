# -*- coding: utf-8 -*-
##############################################################################
#                                                                            #
# Part of Caret IT Solutions Pvt. Ltd. (Website: www.caretit.com).           #
# See LICENSE file for full copyright and licensing details.                 #
#                                                                            #
##############################################################################

{
    'name': "Negative stock not allowed",
    'summary': "Negative stock not allowed",
    'description': """This module used to disallow negative stock from confirm sale order.""",
    'author': 'Caret IT Solutions Pvt. Ltd.',
    'website': 'http://www.caretit.com',
    'support': 'sales@caretit.com',
    'version': '14.0',
    'license': 'LGPL-3',
    'depends': ['sale', 'product'],
    'data': [
        'views/product_template_views.xml'
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
}
