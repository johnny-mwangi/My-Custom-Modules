from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError
from odoo.tools import float_compare, float_round, float_is_zero, OrderedSet
from odoo.tools.populate import compute


class MrpWorkOrderAddons(models.Model):
    _inherit = 'mrp.workorder'

    start_state = fields.Selection([('not_started', 'Not Started'), ('well', 'Well Started')], default='not_started',
                                   string='Start State')


    # This function will ensure that work order does not start without components to consume
    # It also sets the amount to produce based on the ratio
    def button_start(self):

        # Check the amout transfared
        main_mo = self.production_id
        mo = self.env['mrp.production'].search([('name', '=', main_mo.name)])
        if not mo.picking_type_id.bypass_workorder:
           # The code below will ensure that quantity to produce is greater than 1
            if any(((move.amount_real_available / move.product_uom_qty) * mo.product_qty) < 1 for move in mo.move_raw_ids):
                raise ValidationError('Quantity to produce can not be less than one. Please confirm some transfers!!')
            mo.qty_producing = mo.quantity_can_produce

        return super(MrpWorkOrderAddons, self).button_start()

    def action_mark_as_done(self):
        mo = self.production_id
        if not mo.picking_type_id.bypass_workorder:
            if mo.qty_producing > mo.quantity_can_produce > 0:
                raise ValidationError(f'You can only produce {mo.quantity_can_produce} unit(s)')
        return super(MrpWorkOrderAddons, self).action_mark_as_done()

    def button_mark_done(self):
        print('this is mark as done')
        mo = self.production_id
        if not mo.picking_type_id.bypass_workorder:
            if mo.qty_producing > mo.quantity_can_produce > 0:
                self.qty_production = mo.quantity_can_produce
        return super(MrpWorkOrderAddons, self).button_mark_done()

    def button_finish(self):
        print('Shop floor i gat you')
        main_mo = self.production_id
        mo = self.env['mrp.production'].search([('name', '=', main_mo.name)])
        for each in self:
            if each.duration == 0.0:
                raise ValidationError('You Must start the work order to mark as done')
        return super(MrpWorkOrderAddons, self).button_finish()



class BooleanField(models.Model):
    _inherit = 'stock.picking.type'

    bypass_workorder = fields.Boolean('Bypass WorkOrder Restriction')
