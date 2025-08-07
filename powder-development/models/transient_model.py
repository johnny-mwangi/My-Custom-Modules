from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class StartSampleDevelopment(models.TransientModel):
    _name = "start.development"
    _description = 'Start Sample Development Model'

    product_name = fields.Char(string='Product Name')
    suggested_ref = fields.Char(string='Product Code')
    product_reference = fields.Char(string='Fina Product Code')
    elimination_reason = fields.Text(string='Elimination Reason')
    client_comments = fields.Text(string='Client Remarks')
    approval_comments = fields.Text(string='Approval Comments')
    sample_attachment = fields.Binary(string='Sample Approval Attachment')
    coa_reason = fields.Text('Comments')
    uom = fields.Char(string='Unit Of Measure', default='Kg', readonly=True)
    producing_quantity = fields.Float(string='Production Quantity')

    @api.model
    def default_get(self, fields):
        res = super(StartSampleDevelopment, self).default_get(fields)
        if 'sample_id' in self.env.context:
            main_id = self.env.context['sample_id']
            main_record = self.env['powder.sampling'].browse(main_id)
            res['producing_quantity'] = main_record.projected_qty
        return res

    def action_start(self):
        if self.product_name:
            item_id = self.env.context.get('sample_id')
            item = self.env['powder.sampling'].browse(item_id)
            item.product_name = self.product_name
            item.suggested_ref = self.suggested_ref
            item.action_start_effect()
        else:
            raise ValidationError('Please note that to continue you need to fill in the product name')

    def action_submit_code(self):
        if self.product_reference:
            item_id = self.env.context.get('sample_id')
            item = self.env['powder.sampling'].browse(item_id)
            item.product_reference = self.product_reference
            item.end_time = datetime.now()
            item.email_to_adjust_code()

        else:
            raise ValidationError('Please note that to continue you need to fill in the reference code')

    def action_decline(self):
        return {
            'name': 'Are You Sure You want To Eliminate This Sample Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'eliminate.sample',
            'target': 'new',
            'view_id': self.env.ref('powder-development.eliminate_sample_development').id,
            'context': {
                'eliminate_id': self.id,
            },
        }

    def action_decline_effect(self):
        item_id = self.env.context.get('sample_id')
        item = self.env['powder.sampling'].browse(item_id)
        item.elimination_reason = self.elimination_reason
        item.action_eliminate_effect()

    def action_approve_sample(self):
        if self.sample_attachment:
            item_id = self.env.context.get('sample_id')
            item = self.env['powder.sampling'].browse(item_id)
            item.client_comments = self.client_comments
            item.sample_attachment = self.sample_attachment
            item.state = 'done'
            item.client_approval_date = datetime.now()
            item.action_approval_effect()
            item.logging_rejection()
            return {
                'name': 'Powder Sample Development',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'powder.sampling',
            }
        else:
            raise ValidationError('sorry, you should attach a sample attachment')

    def action_adjust(self):
        item_id = self.env.context.get('sample_id')
        item = self.env['powder.sampling'].browse(item_id)
        if self.suggested_ref and self.product_name:
            item.product_name = self.product_name
            item.product_reference = self.suggested_ref
        elif self.product_name and not self.suggested_ref:
            item.product_name = self.product_name
        elif self.suggested_ref and not self.product_name:
            item.product_reference = self.suggested_ref

    def action_decline_sample(self):
        if self.sample_attachment:
            item_id = self.env.context.get('sample_id')
            item = self.env['powder.sampling'].browse(item_id)
            item.client_comments = self.client_comments
            item.sample_attachment = self.sample_attachment
            item.state = 'to_start'
            item.action_send_reject_email()
            item.logging_rejection()
            item.action_deactivate_bom()
            return {
                'name': 'Powder Sample Development',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'powder.sampling',
            }

        else:
            raise ValidationError('sorry, you should attach a sample attachment')

    def action_approve_requisition(self):
        item_id = self.env.context.get('requisition_id')
        item = self.env['material.requisition'].browse(item_id)
        item.approval_comments = self.approval_comments
        item.state = 'pick'
        item.email_to_stores()

    def action_decline_requisition(self):
        item_id = self.env.context.get('requisition_id')
        item = self.env['material.requisition'].browse(item_id)
        item.approval_comments = self.approval_comments
        item.state = 'declined'
        item.email_rejection()

    def action_reject_coa(self):
        item_id = self.env.context.get('coa_id')
        item = self.env['certificate.analysis'].browse(item_id)
        sample = self.env['powder.sampling'].search([('reference', '=', item.reference)], limit=1)
        sample.coa_reason = self.coa_reason
        item.reject_coa_effect()
        return {
            'name': 'Powder Sample Development',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'powder.sampling',
        }

    def action_create_the_manufacturing_order(self):
        if self.producing_quantity:
            item_id = self.env.context.get('sample_id')
            item = self.env['powder.sampling'].browse(item_id)
            item.producing_quantity = self.producing_quantity
            product = self.env['product.product'].search([('name', '=', item.product_name),
                                                          ('default_code', '=', item.product_reference)])
            bom = self.env['mrp.bom'].search([('product_tmpl_id.name', '=', item.product_name), ('active', '=', True)
                                              ], limit=1)
            if not bom:
                raise ValidationError('No BOM Found')
            elif not bom.bom_line_ids:
                raise ValidationError('Please add some BOM components')
            picking = self.env['stock.picking.type'].search([('name', '=', 'Powder Sample Manufacture'),
                                                             ('code', '=', 'mrp_operation')])
            user_id = self.env['res.users'].search([('login', '=', item.requestor.work_email)], limit=1)
            mo = self.env['mrp.production'].create({
                'product_id': product.id,
                'product_qty': item.producing_quantity,
                'bom_id': bom.id,
                'picking_type_id': picking.id,
                'user_id': user_id.id,
                'location_src_id': picking.default_location_src_id.id,
                'location_dest_id': picking.default_location_dest_id.id,
                'sample_id': item.id,
            })
            mo.action_confirm()
            item.client_approval_request()
            bom.active = False
            return {
                'name': 'Manufacturing Orders',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'mrp.production',
                'res_id': mo.id,
            }






class EliminateSampleDevelopment(models.TransientModel):
    _name = "eliminate.sample"
    _description = 'Eliminate Sample Development Request'

    elimination_reason = fields.Text(string='Elimination Reason')

    def confirm(self):
        item_id = self.env.context.get('eliminate_id')
        item = self.env['start.development'].browse(item_id)
        item.elimination_reason = self.elimination_reason
        item.action_decline_effect()
