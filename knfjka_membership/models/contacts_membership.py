import re
from odoo import api, models, fields
import qrcode
import base64
import tempfile
import io

# ------------------------------------------------------------------
# I have created the duplicate field here
class InheritPartners(models.Model):
    _inherit = 'res.partner'


    company_types = fields.Selection([('person', 'Individual'), ('company', 'Company'), ('group', 'Group'),
                                     ('association', 'Association '), ('enterprise', 'Enterprise')],
                                    string='Company type')
    # Additional Fields
    physical_location = fields.Char(string='Physical Location')
    # Group
    group_name = fields.Char(string='Group Name')
    group_purpose = fields.Char(string='Group Purpose')
    group_leader = fields.Char(string='Group Leader')
    # Association
    association_name = fields.Char(string='Association Name')
    association_chair = fields.Char(string='Chairperson')
    association_secretary = fields.Char(string='Secretary')
    association_treasurer = fields.Char(string='Treasurer')
    # Enterprise
    enterprise_owner = fields.Char(string='Enterprise Owner')
    enterprise_name = fields.Char(string='Legal Business Name')
    enterprise_contact = fields.Char(string='Contact Person')