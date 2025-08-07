from odoo import models, fields, api
from odoo.exceptions import ValidationError


class VisitorGatepassWizard(models.TransientModel):
    _name = 'visitor.gatepass.wizard'
    _description = 'Visitor Gatepass Wizard'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    pin = fields.Char(string='PIN', required=True)

    def action_validate(self):
        if self.pin == '73287489':
            return {
                'type': 'ir.actions.act_window',
                'name': 'Visitor Gatepass',
                'res_model': 'visitor.gatepass',
                'view_mode': 'kanban,tree,form',
                'context': {"search_default_currently_in": 1},
                'target': 'current',
            }
        else:
            raise ValidationError('Invalid PIN! Please try again.')
