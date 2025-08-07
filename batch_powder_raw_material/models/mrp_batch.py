from odoo import api, fields, models, _, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError, UserError


class MrpRawMaterialBatch(models.Model):
    _inherit = 'mrp.production'

    batch_count = fields.Integer(string='Batch Count', compute='get_number_of_batch')

    def get_number_of_batch(self):
        for each in self:
            if '-' in each.name:
                batch_is = self.env['batch.raw.material'].search([('parent_mo', '=', each.id)])
                if batch_is:
                    each.batch_count = len(batch_is)
                else:
                    each.batch_count = 0
            else:
                each.batch_count = 0

    def view_batch_generated(self):
        for mo in self:
            return {
                'name': 'Batch Powder Raw Material',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'batch.raw.material',
                'domain': ([('parent_mo', '=', mo.id)])
            }

    # Create Batch Raw Material Forms
    def create_batch_raw_material(self):
        for mo in self:
            # Check if the batch already exists
            batch = self.env['batch.raw.material'].search([
                ('reference', '=', mo.name),
                ('color_code', '=', mo.product_id.default_code)
            ])

            # Create the batch if it doesn't exist
            if not batch and '-' in mo.name and mo.picking_type_id.sequence_code == 'PP':
                batch = self.env['batch.raw.material'].create({
                    'parent_mo': mo.id,
                    'reference': mo.name,
                    'color_code': mo.product_id.default_code,
                    'fjo_no': mo.fjo_number,
                    'quantity': mo.product_qty,
                })
            if batch:
                for each in mo.move_raw_ids:
                    existing_component = self.env['powder.raw_materials'].search([
                        ('product_id', '=', each.product_id.id),
                        ('batch_ids', '=', batch.id)
                    ])

                    if not existing_component:
                        self.env['powder.raw_materials'].create({
                            'raw_material': each.product_id.name,
                            'product_id': each.product_id.id,
                            'batch_ids': batch.id,
                        })
            else:
                continue

