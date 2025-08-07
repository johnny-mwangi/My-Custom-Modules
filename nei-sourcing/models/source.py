from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


class ParametersForSourcing(models.Model):
    _name = "parameters"
    _description = 'Sourcing Parameters model'

    name = fields.Char(string='Parameter Name')
    date = fields.Date(string='Created On')
    state = fields.Selection([('met', 'Met'), ('not', 'Not Met')], default='not', string='State')

    def parameter_met(self):
        self.state = 'met'

    def parameter_not_met(self):
        self.state = 'not'


class QualifyVendor(models.Model):
    _name = "qualify.vendor"
    _description = 'Vendor Check Model'
    _rec_name = 'vendor'

    vendor = fields.Char(string='Vendor', readonly=True)
    product_cost = fields.Float('Product Cost')
    delivery = fields.Float('Delivery Cost')
    time = fields.Integer('Delivery Time (Days)')
    manufacturing = fields.Integer('Manufacturing Time (Days)')
    arq_no = fields.Char('AREQ Number')
    sourcing_no = fields.Char('Source Code')
    parameters = fields.Many2many('parameters', string='Parameters', readonly=True)
    state = fields.Selection([('met', 'Met'), ('not', 'Not Met')], default='not', string='State')
    service_is = fields.Char(string='Is Service')
    attachment = fields.Binary(string='Attachment', attachment=True)
    vendor_parameter = fields.One2many('vendor.parameter', 'parent_vendor', string='Each Vendor Parameter')
    can_be = fields.Char('Can be rejected')
    rejection = fields.Text('Rejection Reason')
    product = fields.Char('Product')

    def select_vendor(self):
        if self.env.user.login == 'topman@neiltd.com' or self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'procurement@neiltd.com':
            box = self.env['sourcing.nei'].search([('sourcing_code', '=', self.sourcing_no), ('product_id', '=', self.product)])
            box.sourcing_stages = 'select'
            box.date_completion = fields.Date.today()
            if box.seller_id and self.env.user.login != 'info@neiltd.com':
                raise ValidationError('Vendor is already selected!!  Only one vendor is allowed')
            else:
                box.seller_id = self.vendor
                box.vendor_state = 'selected'
                box.sourcing_stages = 'select'
                cat = self.env['qualify.vendor'].search([('arq_no', '=', self.arq_no)])
                for mum in cat:
                    mum.can_be = 'No'
                return {
                    'name': 'Sourcing',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'tree,form',
                    'res_model': 'sourcing.nei',
                }
        else:
            raise ValidationError('You are not allowed to make the decision')

    def non_qualify_vendor(self):
        if self.env.user.login == 'topman@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Reject Remarks',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'reject.remarks',
                'target': 'new',
                'view_id': self.env.ref('nei-sourcing.rejection_remarks_form').id,
                'context': {
                    'source_id': self.id,
                },
            }
        else:
            raise ValidationError('Only MD can perform the action')

    def reject_function(self):
        box = self.env['sourcing.nei'].search([('sourcing_code', '=', self.sourcing_no), ('product_id', '=', self.product)])
        box.sourcing_stages = 'new'
        box.service_is = 'Yes'
        cat = self.env['qualify.vendor'].search([('arq_no', '=', self.arq_no)])
        for mum in cat:
            cat.service_is = 'Yes'
            mum.can_be = '-'
        template = self.env.ref('nei-sourcing.mail_template')
        cup = self.env['material.purchase.requisition'].search([('sequence', '=', box.arq_no)])
        email_body = f'To {cup.employee_id.name}' \
                     f'Please note that the vendor request you raised has been rejected' \
                     f'by Managing Director.<br>' \
                     f'Stated reason :- {self.rejection}' \
                     f'kindly review the vendors and resend the request.<br>' \
                     f'Click the link below to review the vendors<br>' \
                     f'https://odoo.neiltd.com/web#id={box.id}&amp;view_type=form&amp;model=sourcing.nei' \
                     f'<br>Kind regards'
        template.write({'email_to': cup.employee_id.work_email,
                        'subject': f'Vendor Selection Request Rejected',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        return {
            'name': 'Sourcing',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'sourcing.nei',
        }

    def approval_request(self):
        cat = self.env['qualify.vendor'].search([('arq_no', '=', self.arq_no)])
        for mum in cat:
            cat.service_is = 'No'
            mum.can_be = 'Yes'
        box = self.env['sourcing.nei'].search([('sourcing_code', '=', self.sourcing_no), ('product_id', '=', self.product)])
        box.sourcing_stages = 'selection_req'
        # box.check_type()
        template = self.env.ref('nei-sourcing.mail_template')
        email_body = f'To Managing Director ,<br>' \
                     f'A vendor selection request for a local sourcing ' \
                     f'number{box.sourcing_code}.' \
                     f'registered by IT assistant has been sent to you for approval.<br>' \
                     f'Click the link below to select the vendor<br>' \
                     f'https://odoo.neiltd.com/web#id={box.id}&amp;view_type=form&amp;model=sourcing.nei' \
                     f'<br>Kind regards'
        template.write({'email_to': 'niraj@neiltd.com',
                        'subject': f'Vendor Selection Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        return {
            'name': 'Sourcing',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'sourcing.nei',
        }


class VendorParameters(models.Model):
    _name = "vendor.parameter"
    _description = 'Vendor Parameter Relationship'

    parameter_name = fields.Char(string='Parameter')
    status = fields.Selection([('met', 'Met'), ('not', 'Not Met')], default='not', string='State')
    parent_vendor = fields.Many2one('qualify.vendor', string='Each Vendor')

    def parameter_met(self):
        main_model_data = self.parent_vendor
        box = self.env['sourcing.nei'].search(
            [('sourcing_code', '=', main_model_data.sourcing_no), ('product_id', '=', main_model_data.product)])
        if box.sourcing_stages == 'select':
            raise ValidationError('You can not make changes to a record')
        else:
            self.status = 'met'

    def parameter_not_met(self):
        self.status = 'not'


class SourcingModel(models.Model):
    _name = "sourcing.nei"
    _description = 'Sourcing model'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'sourcing_code'

    sourcing_code = fields.Char('Sourcing Code',
                                default=lambda self: self.env['ir.sequence'].next_by_code('sourcing.nei.sequence'))
    approved_by = fields.Char('Approved By')
    product_id = fields.Char(string='Product')
    vendor_id = fields.Many2many('res.partner', string="Vendors", tracking=True)
    parameters = fields.Many2many('parameters', string='Parameters', tracking=True)
    arq_no = fields.Char(string='ARQ Number')
    seller_id = fields.Char('Selected vendor', readonly=True)
    vendor_state = fields.Selection([('selected', 'Selected'), ('not', 'Not Selected')], default='not', string='Vendor')
    service_is = fields.Char(string='Is Service')
    product_ref = fields.Char(string='Product Code')
    qty_to_purchase = fields.Float('Quantity')
    date_request = fields.Date('Date Requested', readonly=True, tracking=True)
    date_completion = fields.Date('Date Completed', readonly=True, tracking=True)
    rejection = fields.Text('Rejection Reason', tracking=True)
    requisition_reason = fields.Text('Requisition Reason', readonly=True)
    cancel = fields.Text(string='Cancel Reason', tracking=True)
    description = fields.Text(string='Description', tracking=True, readonly=True)
    sourcing_stages = fields.Selection(
        [('new', 'Pending Sourcing'),
         ('qualify', 'Vendor Qualification'),
         ('selection_req', 'Selection Requested'),
         ('select', 'Vendor Selected'),
         ('done', 'Done'),
         ('cancel', 'Canceled')], default='new',
        string='Sourcing Stages', tracking=True)

    def qualify_vendor(self):
        if not self.vendor_id:
            raise ValidationError("Please fill input Vendors.")
        elif not self.parameters:
            raise ValidationError("Please fill input Parameters.")
        else:
            self.sourcing_stages = 'qualify'
            for vendor_parent in self.vendor_id:
                book = self.env['qualify.vendor'].search(
                    [('arq_no', '=', self.arq_no), ('product', '=', self.product_id)])
                print('John you did it')
                if len(book) == len(self.vendor_id):
                    return {
                        'name': 'Requisition Sourcing',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'tree,form',
                        'res_model': 'qualify.vendor',
                        'domain': [('arq_no', '=', self.arq_no), ('product', '=', self.product_id)]
                    }
                else:
                    self.confirm_sourcing()
                    return {
                        'name': 'Requisition Sourcing',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'tree,form',
                        'res_model': 'qualify.vendor',
                        'domain': [('arq_no', '=', self.arq_no), ('product', '=', self.product_id)]
                    }

    def confirm_sourcing(self):
        document_done = self.env['qualify.vendor']
        for vendor_parent in self.vendor_id:
            main_record = self.env['qualify.vendor'].create({
                'vendor': vendor_parent.name,
                'arq_no': self.arq_no,
                'sourcing_no': self.sourcing_code,
                'service_is': self.service_is,
                'product': self.product_id,
            })

            for parm in vendor_parent:  # Use the parameters from the specific vendor
                for dog in self.parameters:
                    sub_parameters = self.env['vendor.parameter'].create({
                        'parameter_name': dog.name,  # Use the actual parameter data
                        'status': 'not',
                        'parent_vendor': main_record.id,  # Link to the main record
                    })
                document_done += main_record
            # cat = document_done.search([('vendor', '=', vendor_parent.name), ('arq_no', '=', self.arq_no)])
            # if cat:
            #     print('John You are Safe')
            # else:

    def view_vendor(self):
        return {
            'name': 'Requisition Sourcing',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'qualify.vendor',
            'domain': [('arq_no', '=', self.arq_no), ('product', '=', self.product_id)]
        }

    def create_purchase_order(self):
        self.sourcing_stages = 'done'
        ved = self.env['res.partner'].search([('name', '=', self.seller_id)])
        box = self.env['material.purchase.requisition'].search([('sequence', '=', self.arq_no)])
        main_record = self.env['purchase.order'].create({
            'partner_id': ved.id,
            'purchase_source': 'local',
            'partner_ref': self.sourcing_code,
            'arq_number': [(4, box.id, 0)],
        })
        return {
            'name': 'Purchase order',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'purchase.order',
            'res_id': main_record.id
        }

    def cancel_sourcing(self):
        if self.env.user.login == 'procurement@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Cancel Sourcing',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'cancel.sourcing',
                'target': 'new',
                'view_id': self.env.ref('nei-sourcing.action_cancel_sourcing').id,
                'context': {
                    'sourcing_id': self.id,
                },
            }
        else:
            raise ValidationError('Only procurement manager & ERP admin can cancel a sourcing')


class CancelSourcing(models.TransientModel):
    _name = 'cancel.sourcing'
    _description = 'Sourcing Cancel Reason'
    cancel = fields.Text(string='Cancel Reason')

    def action_cancel(self):
        item_id = self.env.context.get('sourcing_id')
        item = self.env['sourcing.nei'].browse(item_id)
        if self.cancel:
            item.cancel = self.cancel
            item.sourcing_stages = 'cancel'
            item.vendor_state = 'selected'
            # update AREQ line to canceled
            areq = self.env['material.purchase.requisition'].search([('sequence', '=', item.arq_no)])
            line = areq.requisition_line_ids.search([('product_id.name', '=', item.product_id)])
            line.purchase_state = 'canceled'
            areq.update_state_manually()
        else:
            raise ValidationError('Please provide a clear reason for the cancellation')
