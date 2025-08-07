# -*- coding: utf-8 -*-

from odoo import models, fields, api


class StockMove(models.Model):
    _inherit = 'stock.move'

    min_qty_from_com = fields.Float('minimum qty done',
        compute='_compute_min_qty_from_com', store=True)

    @api.depends('reserved_availability')
    def _compute_min_qty_from_com(self):
        """ Compute minimum product qty done by available components."""
        for rec in self:
            rec.min_qty_from_com = 0.000
            if rec.raw_material_production_id and rec.reserved_availability != 0.00:
                rec.min_qty_from_com = (rec.reserved_availability/rec.product_uom_qty)\
                *rec.raw_material_production_id.product_qty
