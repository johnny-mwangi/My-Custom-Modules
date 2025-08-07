from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError
from odoo.tools import float_compare, float_round, float_is_zero, OrderedSet
from odoo.tools.populate import compute


class MrpWorkOrderAddons(models.Model):
    _inherit = 'stock.move'

    amount_transferred = fields.Float(string='Total Quantity Transferred', compute='get_the_total_amount_transferred')
    amount_real_available = fields.Float(string='Quantity Available', compute='get_the_real_consumed_amount')
    amount_consumed = fields.Float(string='Consumed', default=0.00, readonly=True)

    def get_the_real_consumed_amount(self):
        for record in self:
            amount_used = record.amount_transferred - record.amount_consumed
            record.amount_real_available = amount_used

    # Getting the amount transferred
    def get_the_total_amount_transferred(self):
        for record in self:
            if record.workorder_id:
                main_mo = record.workorder_id.production_id
                transfers = self.env['stock.picking'].search([
                    ('location_dest_id', '=', main_mo.location_src_id.id),
                    ('state', '=', 'done'),
                    ('group_id', '=', main_mo.procurement_group_id.id), ('group_id', '!=', False),
                ])

                # Calculate the total quantity_done for the product in all relevant stock moves
                total_quantity_done = 0.0
                for picking in transfers:
                    moves = picking.move_ids_without_package.filtered(
                        lambda m: m.state == 'done' and m.product_id == record.product_id)
                    total_quantity_done += sum(moves.mapped('quantity'))
                record.amount_transferred = total_quantity_done
            else:
                record.amount_transferred = 0.0
