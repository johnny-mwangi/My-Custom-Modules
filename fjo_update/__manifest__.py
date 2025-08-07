# -*- coding: utf-8 -*-
##############################################################################
#                                                                            #
# Part of Caret IT Solutions Pvt. Ltd. (Website: www.caretit.com).           #
# See LICENSE file for full copyright and licensing details.                 #
#                                                                            #
##############################################################################

{
    'name': "FJO Application",
    'summary': "Sort Out the negative stock issue",
    'description': """Factory Job Order Application.""",
    'author': 'Nationwide IT.',
    'support': 'info@neiltd.com',
    'version': '14.0',
    'license': 'LGPL-3',
    'depends': ['sale', 'product'],
    'data': [
        'security/ir.model.access.csv',
        'views/menu.xml',
        'views/wizard.xml',
        'views/fjo_sequence.xml',
        'views/fjo_update.xml',
        'views/mail_template.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
}
