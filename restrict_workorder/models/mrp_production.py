from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError
from odoo.tools import float_compare, float_round, float_is_zero, OrderedSet
from odoo.tools.populate import compute


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    quantity_can_produce = fields.Integer(string='Can Produce Quantity', compute='get_amount_that_can_be_produced')
    # qty_producing = fields.Float(string='My Replacemet', compute='get_this_amount')

    def get_amount_that_can_be_produced(self):
        for record in self:
            ratios = [(move.amount_real_available / move.product_uom_qty) * record.product_qty for move in record.move_raw_ids
                      if
                      move.quantity > 0]
            if ratios:
                record.quantity_can_produce = int(min(ratios))
            else:
                record.quantity_can_produce = 0

    def button_mark_done(self):
        for mo in self:
            if not mo.picking_type_id.bypass_workorder:
                # Check the amount produced
                amount_produced = mo.qty_producing
                bom = mo.bom_id

                for each in mo.move_raw_ids:
                    consumption = bom.bom_line_ids.search([('product_id', '=', each.product_id.id)], limit=1)
                    to_produce_one = consumption.product_qty / bom.product_qty
                    total_consumed = (to_produce_one * amount_produced) + each.amount_consumed
                    each.amount_consumed = total_consumed

                if mo.qty_producing > mo.quantity_can_produce > 0:
                    raise ValidationError(f'You can only produce {mo.quantity_can_produce} unit(s)')

            # Call the super method to mark done and generate backorders if needed
        result = super(MrpProduction, self).button_mark_done()
        for mo in self:
            if not mo.picking_type_id.bypass_workorder:
                for related_mo in mo.procurement_group_id.mrp_production_ids:
                    if related_mo.state in ['confirmed', 'progress']:
                        # Iterate over the raw moves in the related MO
                        for move_line in related_mo.move_raw_ids:
                            # Iterate over the raw moves in the current MO
                            for each_move in mo.move_raw_ids:
                                if move_line.product_id.id == each_move.product_id.id:
                                    move_line.amount_consumed = each_move.amount_consumed
                                    move_line.quantity = move_line.amount_real_available

        return result
