from odoo import fields, models


class Materials(models.Model):
    _name = 'materials.repeating_items'  # Model name
    _description = 'Material Items'     # Model description

    material = fields.Char(string='Material', required=True)
    quantity = fields.Char(string='Quantity', required=True)
    Remarks = fields.Char(string='Remarks', required=False)
    UnitOfMeasure = fields.Many2one('uom.uom', string='Unit Of Measure', required=True)
    Returnable = fields.Selection([('Returnable', 'Returnable'), ('Non Returnable', 'Non Returnable')],
                                  string="Returnable", required=True)
    Issue = fields.Selection([('gc','Good Condition'),('dm','Damaged')],string="Return condition")
    retdate = fields.Date(string="Return Date")
    gate_pass_id = fields.Many2one('gate.pass', string='Gate Pass')
    gate_pasy_status = fields.Selection(
        related='gate_pass_id.status',
        string='Gate Pass',
        store=True,
        readonly=True
    )

    def Return(self):
        for record in self:
            record.update({'Returnable': 'Non Returnable'})
            record.write(
                {'retdate': fields.Date.today(),})
            record.update({'Issue': 'gc'})

    def damaged(self):
        for record in self:
            record.update({'Returnable': 'Non Returnable'})
            record.write(
                {'retdate': fields.Date.today(), })
            record.update({'Issue': 'dm'})

    # @api.depends('gate_pass_id.status')
    def compute_gate_pass_status(self):
        for record in self:
            if record.gate_pass_id and record.gate_pass_id.status == 'check':
                record.gate_pass_status = True
            else:
                record.gate_pass_status = False

    gate_pass_status = fields.Boolean(
        compute='_compute_gate_pass_status',
        string='Gate Pass Status',
        store=True
    )

