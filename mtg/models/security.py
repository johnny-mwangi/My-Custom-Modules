from odoo.exceptions import ValidationError

from odoo import api, fields, models, http


class SecurityPin(models.TransientModel):
    _name = 'security.pin'
    _description = 'Approval Pin'

    pin = fields.Char(string='Security pin')

    def security_approve_gate_pass(self):
        if self.pin == "7328":
            gate_pass_id = self.env.context.get('gate_pass_id')
            gate_pass = self.env['gate.pass'].browse(gate_pass_id)

            if gate_pass:
                gate_pass.write({'state': 'Approved'})
                if any(item.Returnable == 'Returnable' for item in gate_pass.repeating_item_ids):
                    gate_pass.status = 'open'
                else:
                    gate_pass.status = 'closed'
        else:
            raise ValidationError('Incorrect security PIN.')

    def security_reject_gate_pass(self):
        if self.pin == "7328":
            gate_pass_id = self.env.context.get('gate_pass_id')
            gate_pass = self.env['gate.pass'].browse(gate_pass_id)

            if gate_pass:
                gate_pass.write({'state': 'Rejected'})
                gate_pass.status = 'Reject'
        else:
            raise ValidationError('Incorrect security PIN.')
