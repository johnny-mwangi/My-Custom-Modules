from odoo.exceptions import ValidationError
from collections import defaultdict
from odoo import api, fields, models, http

class PpeIssuance(models.Model):
    _name = "ppe.issued"
    _description = 'Issued PPEs'

    ppe_name = fields.Many2one('product.product', string='PPE Name', domain="[('can_be_expensed', '=', False)]")
    issued_to = fields.Many2one('hr.employee', string='Issued To', required=True)
    date_issued = fields.Date(string='Issuance Date', default=lambda self: fields.Date.today(), readonly=True)
    signature_b = fields.Binary(string='Received By Signature', attachment=False)
    transfer_id = fields.Many2one('stock.picking', string='Transfer')
    available = fields.Float(string='Available Quantity', related='ppe_name.qty_available')
    quantity = fields.Float('Quantity Issued', default='1.0')
    return_dare = fields.Date('Return Date', readonly=True)
    uom_id = fields.Many2one('uom.uom', string="Unit Of Measure", related='ppe_name.uom_id', readonly=False)
    owner_record_id = fields.Many2one('ppe.management', string='Record Id')
    ret_state = fields.Selection([('issued', 'Issued'), ('lost', 'Lost'), ('return', 'Returned')], default='issued')
    # source_location_id = fields.Many2one('stock.location', string="Source Location", default= 8)
    # destination_location_id = fields.Many2one('stock.location', string="Destination Location", default= 70)
    picking_type_id = fields.Many2one('stock.picking.type', 'Purchase Operation Type', default=lambda self: self._default_picking_type())
    transfer_initiated = fields.Boolean(default=False)

    @api.model
    def _default_picking_type(self):
        type_obj = self.env['stock.picking.type']
        company_id = self.env.context.get('company_id') or self.env.user.company_id.id
        types = type_obj.search([('code', '=', 'internal'), ('sequence_code', '=', "PPE/OUT")])
        if not types:
            types = type_obj.search([('code', '=', 'incoming'), ('warehouse_id', '=', False)])
        return types[:1]


class HrEmployee(models.Model):
    _inherit = 'stock.picking'

    filter = fields.Float(string="Filter", invisible=True)
    employee_name = fields.Char(String='Employee')






