import re

from odoo import api, fields, models, _, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError, UserError


class MrpAddons(models.Model):
    _inherit = 'mrp.production'

    commitment_date = fields.Datetime(string='Commitment Date', required=False, tracking=True)
    fjo_number = fields.Integer('FJO Number', required=False, default=None, tracking=True)
    approval_comments = fields.Text('Approval Comments', tracking=True, readonly=True)
    adjustment_reason = fields.Text('Reason For Adjustment', tracking=True, readonly=True)
    suggested_date = fields.Datetime('Suggested Date')
    suggest_state = fields.Selection([('in_pro', 'In Progress'), ('done', 'Done')],
                                     string='Suggestion state')
    approval_state = fields.Selection([('new', 'New'), ('p_stores', 'Pending Stores Approval'),
                                       ('p_approval', 'pending Approval'),
                                       ('approve', 'Approved')],
                                      string='Approval State')
    delay_time = fields.Float('Delay Time(Hrs)', compute='timer_check')
    spent_time = fields.Float('Time Delay')
    customer = fields.Char(string='Customer Ref')
    effect = fields.Selection([('no', 'No'), ('yes', 'Yes')], default='no')
    attach = fields.Selection([('no', 'No'), ('yes', 'Yes')], default='no')
    program_attachment = fields.Binary(string='Program Attachment')
    final_quantity = fields.Integer(string='Final Product Qty')
    # picking_type_id = fields.Many2one(
    #     'stock.picking.type', 'Operation Type',
    #     domain="[('code', '=', 'mrp_operation'), ('company_id', '=', company_id)]",
    #     default=_get_default_picking_type, required=True, check_company=True,
    #     readonly=True, states={'draft': [('readonly', False)]})

    @api.depends('origin')
    def fjo_number_in_op(self):
        if self.origin:
            part1, part2 = self.origin.split('/')
            if part1 == 'OP':
                self.fjo_number = part2

    @api.model
    def check_fjo_number_format(self):
        for record in self:
            if record.picking_type_id.fjo and (
                    self.env.user.login == 'cnc@neiltd.com' or self.env.user.login == 'stores@neiltd.com'):
                if not record.fjo_number or record.fjo_number == 0:
                    raise ValidationError('FJO Number is required.')
            elif not record.picking_type_id.fjo:
                record.fjo_number = None
            else:
                self.fjo_number_in_op()

    @api.depends('approval_state', 'picking_type_id', 'attach')
    @api.onchange('picking_type_id')
    def compute_approval_status(self):
        if self.picking_type_id.needs_approval:
            self.approval_state = 'new'
            self.attach = 'yes'
        else:
            self.approval_state = None
            self.attach = 'no'

    @api.depends('commitment_date', 'date_finished')
    def timer_check(self):
        for record in self:
            if record.commitment_date and record.date_finished:
                time_difference = (record.date_finished - record.commitment_date).total_seconds() / 3600.0
                record.delay_time = time_difference
            else:
                record.delay_time = 0.0

    # ----- Request Approval ----------
    def confirm_pro_max(self):
        for record in self:
            if record.picking_type_id.needs_approval:
                route_names = self.bom_id.bom_line_ids.product_id.route_from_categ_ids.mapped('name')
                if any(route_name.startswith('Stores') for route_name in route_names):
                    self.mo_approval_request_email()
                    self.approval_state = 'p_approval'
                else:
                    raise ValidationError('The MO will not need approval')

    def stores_approval_function(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'stores@neiltd.com':
            return {
                'name': 'Approve MO Request',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'date.adjust',
                'target': 'new',
                'view_id': self.env.ref('fjo_update.mo_approval').id,
                'context': {
                    'mo_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not allowed to perform this action')

    # --------Approving the request---------
    def approve_the_request(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            return {
                'name': 'Approve MO Request',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'date.adjust',
                'target': 'new',
                'view_id': self.env.ref('mrp-addon.request_mo_approval_form').id,
                'context': {
                    'mo_id': self.id,
                },
            }
        else:
            raise ValidationError('Access Denied')

    def action_confirm(self):
        for item in self:
            if item.approval_state == 'new' or item.approval_state == 'p_approval' or item.approval_state == 'p_stores':
                route_names = self.bom_id.bom_line_ids.product_id.route_from_categ_ids.mapped('name')
                for route_name in route_names:
                    if route_name.startswith('Stores'):
                        raise ValidationError('Material MOs Needs MD Approval, Please Send an Approval Request.')
            item.check_fjo_number_format()
            item.check_date_field()
        res = super(MrpAddons, self).action_confirm()
        return res

    def open_request_wizard(self):
        if self.suggest_state == 'in_pro':
            pass
        else:
            return {
                'name': 'Date Adjustment Request',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'date.adjust',
                'target': 'new',
                'view_id': self.env.ref('mrp-addon.request_date_adjustment_form').id,
                'context': {
                    'adjust_id': self.id,
                },
            }

    def open_approve_wizard(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            return {
                'name': 'Date Adjustment Request',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'date.adjust',
                'target': 'new',
                'view_id': self.env.ref('mrp-addon.request_date_adjustment_approval_form').id,
                'context': {
                    'adjust_id': self.id,
                },
            }
        else:
            raise ValidationError('Access Denied')

    def check_date_field(self):
        for record in self:
            if self.env.user.login == 'cnc@neiltd.com' or self.env.user.login == 'stores@neiltd.com':
                if not record.commitment_date and record.picking_type_id.commitment_date_t:
                    raise ValidationError("Please input the Commitment Date.")
                elif not record.picking_type_id.commitment_date_t:
                    record.commitment_date = None
                else:
                    print('Okey')
            else:
                pass

    # ---------Request Approval------------------------------
    def mo_approval_request_email(self):
        # self.approval_state = 'p_approval'
        template = self.env.ref('mrp-addon.mail_template_date_adjust')
        email_body = f'To Managing Director ,<br>' \
                     f'Kindly note that an MO has been sent to you for approval.<br>' \
                     f'Click the link below to accept or reject the request<br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=mrp.production' \
                     f'<br>Kind regards' \
                     f'<br>'
        template.write({'email_to': 'niraj@neiltd.com', 'subject': f'MO Approval Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'MO Approval Request')

    def mo_approval_confirm_email(self):
        template = self.env.ref('mrp-addon.mail_template_date_adjust')
        email_body = f'To Production Manager ,<br>' \
                     f'Note that your MO approval request has been approved.' \
                     f'Click the link below for more details<br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=mrp.production' \
                     f'<br>Kind regards' \
                     f'<br>'
        template.write({'email_to': 'pm@neiltd.com, cnc@neiltd.com', 'subject': f'MO Approved',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'MO Approved')

    def mo_approval_reject_email(self):
        template = self.env.ref('mrp-addon.mail_template_date_adjust')
        email_body = f'To Production Manager ,<br>' \
                     f'Note that your MO approval request has been reject.' \
                     f'Click the link for more details<br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=mrp.production' \
                     f'<br>Kind regards' \
                     f'<br>'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'pm@neiltd.com, cnc@neiltd.com', 'subject': f'Material MO Approved',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'MO Approved')

    def date_adjust_request_email(self):
        touch = self.env.ref('mrp-addon.mail_template_date_adjust')
        email_body = f'To Top Management ,<br>' \
                     f'Kindly note that there is a commitment date adjustment' \
                     f' request.<br> ' \
                     f'Commitment date change requested :- {self.suggested_date}<br>' \
                     f'Reason for adjustments:- {self.adjustment_reason}<br>' \
                     f'Click the link below to accept or reject the request<br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=mrp.production' \
                     f'<br>Kind regards' \
                     f'<br>'
        touch.write({'email_from': 'info@neiltd.com',
                     'email_to': 'topman@neiltd.com', 'subject': f'Commitment Date Adjustment Request',
                     'body_html': email_body})
        touch.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Commitment Date Adjustment Request')

    def date_adjust_approval_email(self):
        touch = self.env.ref('mrp-addon.mail_template_date_adjust')
        email_body = f'To Production Manager ,<br>' \
                     f'Kindly note that the commitment date adjustment' \
                     f' request has been Approved.<br> ' \
                     f'Remarks: {self.approval_comments}<br>' \
                     f'Date adjustment is from :- {self.commitment_date}. <br>To:- {self.suggested_date}<br>' \
                     f'Click the link below to accept or reject the request<br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=mrp.production' \
                     f'<br>Kind regards' \
                     f'<br>'
        touch.write({'email_to': 'pm@neiltd.com, cnc@neiltd.com', 'subject': f'Commitment Date Adjustment Approved',
                     'body_html': email_body})
        touch.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Commitment Date Adjustment Approved')

    def date_adjust_rejection_email(self):
        touch = self.env.ref('mrp-addon.mail_template_date_adjust')
        email_body = f'To Production Manager ,<br>' \
                     f'Kindly note that the commitment date adjustment' \
                     f' request has been Rejected.<br> ' \
                     f'Date adjustment is from :- {self.commitment_date}. <br>To:- {self.suggested_date}<br>' \
                     f'Remarks stated:- {self.approval_comments}<br>' \
                     f'Click the link below to accept or reject the request<br>' \
                     f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=mrp.production' \
                     f'<br>Kind regards' \
                     f'<br>'
        touch.write({'email_to': 'pm@neiltd.com, cnc@neiltd.com', 'subject': f'Commitment Date Adjustment Rejected',
                     'body_html': email_body})
        touch.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Commitment Date Adjustment Rejected')

    def update_sub_fjo(self):
        item = self.env['fjo.sub'].search([('sub_fjo', '=', self.sub_fjo), ('state', '=', 'sent')])
        if self.picking_type_id.fjo:
            for each in item:
                part1, part2 = each.parent_fjo.split('-')
                if int(part2) == int(self.fjo_number):
                    each.state = 'done'
                else:
                    print('The product is here')
        else:
            print('This is outside the bracket')


class AdjustDateWizard(models.TransientModel):
    _name = "date.adjust"
    _description = 'Adjust Commitment Date'

    new_commitment_date = fields.Datetime(string='New Commitment Date')
    approval_comments = fields.Text('Remarks')
    adjustment_reason = fields.Text('Reason For Adjustment')
    item_approval = fields.Text('Approval Comments')
    comments = fields.Text('Stores Approval Comments')

    def send_adjust_request(self):
        item_id = self.env.context.get('adjust_id')
        item = self.env['mrp.production'].browse(item_id)
        item.suggested_date = self.new_commitment_date
        item.suggest_state = 'in_pro'
        item.adjustment_reason = self.adjustment_reason
        item.date_adjust_request_email()

    def approve_adjustment_date(self):
        item_id = self.env.context.get('adjust_id')
        item = self.env['mrp.production'].browse(item_id)
        item.commitment_date = item.suggested_date
        item.approval_comments = self.approval_comments
        item.suggest_state = 'done'
        item.date_adjust_approval_email()

    def approve_mo(self):
        item_id = self.env.context.get('mo_id')
        item = self.env['mrp.production'].browse(item_id)
        item.approval_state = 'approve'
        item.effect = 'yes'
        item.approval_comments = self.item_approval
        item.action_confirm()
        item.mo_approval_confirm_email()

    def rejected_mo(self):
        item_id = self.env.context.get('mo_id')
        item = self.env['mrp.production'].browse(item_id)
        item.approval_state = 'new'
        item.effect = 'yes'
        item.approval_comments = self.item_approval
        item.mo_approval_reject_email()

    def rejected_adjustment_date(self):
        item_id = self.env.context.get('adjust_id')
        item = self.env['mrp.production'].browse(item_id)
        item.approval_comments = self.approval_comments
        item.suggest_state = 'done'
        item.date_adjust_rejection_email()

    def approve(self):
        item_id = self.env.context.get('mo_id')
        item = self.env['mrp.production'].browse(item_id)
        item.stores_comments = self.comments
        if item.picking_type_id.needs_approval:
            item.approval_state = 'p_approval'
            item.fjo_state = 'done'
            item.mo_approval_request_email()
        elif not item.picking_type_id.needs_approval:
            item.approval_state = 'approve'
            item.fjo_state = 'done'
            item.action_confirm()

    def stores_rejected_mo(self):
        item_id = self.env.context.get('mo_id')
        item = self.env['mrp.production'].browse(item_id)
        item.fjo_state = 'new'
        item.stores_comments = self.comments


class BooleanField(models.Model):
    _inherit = 'stock.picking.type'

    commitment_date_t = fields.Boolean('Commitment Date Required?')
    needs_approval = fields.Boolean('Needs Approval?(MD)')
    fjo = fields.Boolean('FJO Required')
    stores_approval = fields.Boolean('Need Stores Approval')
