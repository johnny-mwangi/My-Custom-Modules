from odoo import api, fields, models

class GatePassTransfer(models.Model):
    _name = "gate.pass.transfer"
    _description = 'Gate Pass Record'
    Requester = fields.Char(string="Requester", required=True)
    AuthorizedBy = fields.Char(string="Authorized By", required=True)
    CheckedBy = fields.Char(string="Checked By", required=True)
    Name = fields.Char(string="Name", required=True)
    Company = fields.Char(string="Company", required=True)
    VehicleNumber = fields.Char(string="Vehicle Number")
    GatePassDate = fields.Char(string="Date", required=True)
    Reason = fields.Char(string="Reason")

    repeating_item_ids = fields.One2many('materials.repeating_items', 'gate_pass_id', string='Material Items')
    status = fields.Selection([
        ('draft', 'Pending Approval'),
        ('Approved', 'Approved'),
        ('Reject', 'Rejected'),
        ('RejCheck', 'Rejected'),
        ('check', 'Allowed')
    ], string='Status', default='draft')
    source_location_id = fields.Many2one('gate.pass', string='Source Location')
    destination_location_id = fields.Many2one('gate.pass', string='Destination Location')
    product_id = fields.Many2one('product.product', string='Product')
    quantity = fields.Float(string='Quantity')