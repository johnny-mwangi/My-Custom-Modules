from odoo import models, fields, api
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import datetime, date, timedelta
from datetime import timedelta


class RawMaterialModel(models.Model):
    _name = 'material.requisition'
    _description = 'Powder Sample Development Raw Material Requisition Discarded'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'requisition_Number'
    _order = "id desc"

    requisition_Number = fields.Char(string='Requisition Number', readonly=True)
    employee = fields.Many2one('hr.employee', string='Employee')
    approval_comments = fields.Text(string='Approval Comments', readonly=True, tracking=True)
    state = fields.Selection([('new', 'New'), ('approval', 'Pending Approval'), ('pick', 'To Pick'), ('done', 'Done'),
                              ('declined', 'Rejected')],
                             string='Status', default='new', tracking=True)
    item_ids = fields.One2many('raw.material.lines', 'certificate_ids', string='Parameters')
    request_date = fields.Date(string='Date Requested', readonly=True, default=lambda self: fields.Date.today())
    counter = fields.Integer(compute='get_transfers_to')
    reason = fields.Text(string='Requisition Reason')

    def get_transfers_to(self):
        for vc in self:
            vcs = self.env['stock.picking'].search([('origin', '=', self.requisition_Number)])
            vc.counter = len(vcs)

    def open_transfers(self):
        return {
            'name': 'Sample Development Raw Material Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'stock.picking',
            'domain': [('origin', '=', self.requisition_Number)],
        }

    def submit_request(self):
        self.state = 'approval'
        self.requisition_Number = self.env['ir.sequence'].next_by_code('sample.raw_materials')
        template = self.env.ref('powder-development.mail_template_main_powder_raw_material')
        email_body = f'Dear MD,<br>' \
                     f'Kindly note that {self.employee.name} has raised  a powder development sample ' \
                     f'raw material requisition of number {self.requisition_Number}. ' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=material.requisition'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'niraj@neiltd.com',
                        'subject': f'Sample Development Request Raw Material Requisition',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def action_approve_decline(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            return {
                'name': 'Approve Requisition',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'start.development',
                'target': 'new',
                'view_id': self.env.ref('powder-development.approve_raw_material_request').id,
                'context': {
                    'requisition_id': self.id,
                },
            }
        else:
            raise ValidationError('Only MD can approve raw material requisition')

    def email_to_stores(self):
        template = self.env.ref('powder-development.mail_template_main_powder_raw_material')
        email_body = f'Dear Store Manger,<br>' \
                     f'Kindly note that {self.employee.name} has raised  a powder development sample ' \
                     f'raw material requisition of number {self.requisition_Number}, ' \
                     f'that has been approved by the Managing Director. Please prepare to issue the materials.<br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=material.requisition'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'stores@neiltd.com, stores1@neiltd.com',
                        'subject': f'Sample Development Request Raw Material Requisition',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.email_to_requestor()

    def email_to_requestor(self):
        template = self.env.ref('powder-development.mail_template_main_powder_raw_material')
        email_body = f'Dear {self.employee.name},<br>' \
                     f'Kindly note that your powder development sample ' \
                     f'raw material requisition of number {self.requisition_Number}, ' \
                     f'has been approved by the MD. Please make plans and pick the materials from stores.<br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=material.requisition'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.employee.work_email,
                        'subject': f'Sample Development Request Raw Material Requisition',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def create_picking(self):
        if self.env.user.login == 'stores@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            self.state = 'done'
            picking_types = self.env['stock.picking.type'].search(
                [('code', '=', 'internal'), ('sequence_code', '=', "PSRM/IN")])
            destination_location = self.env['stock.location'].search([('name', '=', 'Powder Raw Materials')])
            stock_picking = self.env['stock.picking'].create({
                'picking_type_id': picking_types.id,
                'location_id': 8,
                'location_dest_id': destination_location.id,
                'origin': self.requisition_Number,
            })
            for line in self.item_ids:
                stock_move = self.env['stock.move'].create({
                    'name': line.product_id.name,
                    'product_id': line.product_id.id,
                    'product_uom_qty': line.quantity,
                    'picking_id': stock_picking.id,
                    'product_uom': line.product_id.uom_id.id,
                    'location_id': 8,
                    'location_dest_id': destination_location.id,
                })
            stock_picking.action_confirm()
        else:
            raise ValidationError('You are not allowed to create picking')

    def email_rejection(self):
        template = self.env.ref('powder-development.mail_template_main_powder_raw_material')
        email_body = f'Dear {self.employee.name},<br>' \
                     f'Kindly note that your powder development sample ' \
                     f'raw material requisition of number {self.requisition_Number}, ' \
                     f'has been rejected by the MD.' \
                     f'for {self.approval_comments} reason.<br>' \
                     f'Click the link below for more details <br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=material.requisition'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.employee.work_email,
                        'subject': f'Sample Development Request Raw Material Requisition',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)




