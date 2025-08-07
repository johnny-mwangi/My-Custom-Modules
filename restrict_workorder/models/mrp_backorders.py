from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError
from odoo.tools import float_compare, float_round, float_is_zero, OrderedSet
from odoo.tools.populate import compute


class MrpBackorders(models.TransientModel):
    _inherit = 'mrp.production.backorder'

    def action_backorder(self):
        # Check the amount produced
        if not self.mrp_production_ids.picking_type_id.bypass_workorder:
            amount_produced = self.mrp_production_ids.qty_producing
            # Check the bom
            bom_pro = self.mrp_production_ids.bom_id
            bom = bom_pro[0]
            for each in self.mrp_production_ids.move_raw_ids:
                consumption = bom.bom_line_ids.search([('product_id', '=', each.product_id.id)], limit=1)
                to_produce_one = consumption.product_qty / bom.product_qty
                total_consumed = (to_produce_one * amount_produced) + each.amount_consumed
                each.amount_consumed = total_consumed
        return super(MrpBackorders, self).action_backorder()

    def update_amount_consumed(self):
        if not self.mrp_production_ids.picking_type_id.bypass_workorder:
            # Check the amount produced
            amount_produced = self.mrp_production_ids.qty_producing
            # Check the bom
            bom_pro = self.mrp_production_ids.bom_id
            bom = bom_pro[0]
            for each in self.mrp_production_ids.move_raw_ids:
                consumption = bom.bom_line_ids.search([('product_id', '=', each.product_id.id)], limit=1)
                to_produce_one = consumption.product_qty / bom.product_qty
                total_consumed = (to_produce_one * amount_produced) + each.amount_consumed
                each.amount_consumed = total_consumed


