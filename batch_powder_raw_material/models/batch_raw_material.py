from odoo import api, fields, models, _, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError, UserError

class BatchRawMaterials(models.Model):
    _name = 'batch.raw.material'
    _description = 'Batch Raw Material Model'
    _order = 'id desc'
    _rec_name = 'parent_mo'

    parent_mo = fields.Many2one('mrp.production', string='MO Reference', readonly=True)
    reference = fields.Char(string='MO Reference')
    quantity = fields.Float(string='Quantity To Produce', readonly=True)
    producing_quantity = fields.Float(string='Quantity', compute='get_production_qty')
    color_code = fields.Char(string='Color Code', readonly=True)
    fjo_no = fields.Integer(string='FJO Number')
    raw_material_ids = fields.One2many('powder.raw_materials', 'batch_ids', string='Raw Materials')

    def get_production_qty(self):
        for each in self:
            if each.parent_mo:
                each.producing_quantity = each.parent_mo.product_qty
            else:
                each.producing_quantity = 0


class ActualRawMaterials(models.Model):
    _name = 'powder.raw_materials'
    _description = 'Batch Raw Material Sub Model'

    raw_material = fields.Char(string='Raw Material')
    bags = fields.Integer(string='Bags', readonly=True)
    big_scale = fields.Float(string='Big Scale(Kg)', compute='get_amount_to_big_scale')
    small_scale = fields.Float(string='Small Scale(g)', compute='get_amount_to_scale', digits=(16, 4))
    remarks = fields.Text(string='Remarks')
    checks = fields.Boolean(string='Check Box')
    batch_ids = fields.Many2one('batch.raw.material', string='Batch Ids')
    product_id = fields.Many2one('product.product', string='Raw Material')

    def get_amount_to_scale(self):
        for each in self:
            if each.batch_ids and each.batch_ids.parent_mo and each.product_id:
                actual_record = each.batch_ids.parent_mo.move_raw_ids.search([('product_id', '=', each.product_id.id),
                                                                              ('raw_material_production_id.name', '=', each.batch_ids.reference)])
                if actual_record.product_uom.name == 'kg' and actual_record.product_uom_qty < 0.6:
                    grams_weight = actual_record.product_uom_qty * 1000
                    each.small_scale = grams_weight
                elif actual_record.product_uom.name == 'g' and actual_record.product_uom_qty <= 600:
                    each.small_scale = actual_record.product_uom_qty
                else:
                    each.small_scale = 0.0

    def get_amount_to_big_scale(self):
        for each in self:
            if each.batch_ids and each.batch_ids.parent_mo and each.product_id:
                actual_record = each.batch_ids.parent_mo.move_raw_ids.search([('product_id', '=', each.product_id.id),
                                                                              ('raw_material_production_id.name', '=', each.batch_ids.reference)])
                if actual_record.product_uom.name == 'kg' and actual_record.product_uom_qty > 0.6:
                    each.big_scale = actual_record.product_uom_qty
                elif actual_record.product_uom.name == 'g' and actual_record.product_uom_qty > 600:
                    quantity = actual_record.product_uom_qty/1000
                    each.big_scale = quantity
                else:
                    each.big_scale = 0.0





