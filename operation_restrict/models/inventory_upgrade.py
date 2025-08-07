from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class InventoryUpdate(models.Model):
    _inherit = "stock.picking"

    @api.depends('picking_type_id')
    @api.onchange('picking_type_id')
    def disallow_creation(self):
        if self.picking_type_id.restrict and self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            print('This action is allowed')
        elif not self.picking_type_id.restrict:
            print('The check is not active')
        else:
            self.picking_type_id = None
            raise ValidationError('Oops! Looks like things are not going well as they are supposed to')


class TransferRestriction(models.Model):
    _inherit = 'stock.picking.type'

    restrict = fields.Boolean(string='Restrict Transfer Creation')
