from odoo import models, fields, api, tools
from odoo import models, fields, api, SUPERUSER_ID
from odoo.exceptions import ValidationError, MissingError, UserError
from datetime import datetime, date, timedelta
from datetime import timedelta


class ImportTracking(models.Model):
    _name = 'import.tracking'
    _description = 'Import Tracking Application'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Reference')
    state = fields.Selection([('sourcing', 'Sourcing'),
                              ('opo', 'OPO'), ('import_declaration', 'Import Declaration'),
                              ('advance_payment', 'Advance Payment'), ('production', 'Production'),
                              ('inspection_packaging', 'Inspection & Packaging'), ('high_sea', 'High Seas'),
                              ('clearance', 'Clearance'),
                              ('in_transit', 'In Transit'), ('landed_cost', 'Landed Cost'),
                              ('costing_approval', 'Costing Approval'), ('done', 'Done')], string='State',
                             default='sourcing', tracking=True)
    # Sourcing Fields
    sourcing_attachment = fields.Many2many('ir.attachment', string='Sourcing Attachments')
    platform = fields.Char(string='Platform')
    platform_id = fields.Many2one('platform', string='Platform')
    title = fields.Char(string='Title')
    vendor = fields.Many2one('res.partner', string='Vendor')

    # OPO fields
    purchase_id = fields.Many2one('purchase.order', string='Purchase Order', domain=[('name', 'ilike', 'OPO')])

    # Import Declaration
    import_declaration_attachment = fields.Many2many('ir.attachment', 'import_tracking_payment_rel',
                                                     string='Import Declaration Attachments')

    # Advance Payment Fields
    advance_payment_attachment = fields.Many2many('ir.attachment', 'advance_payment_attachment_ids',
                                                  string='Advance Payment Attachments')

    # production
    production_attachment = fields.Many2many('ir.attachment', 'production_payment_rel',
                                             string='Production Attachments')
    production_target_date = fields.Datetime(string='Production Target Date')
    production_actual_date = fields.Datetime(string='Production Actual Date')
    production_delay = fields.Float(string='Production Delay', compute='get_time_delay')

    # inspection
    inspection_attachment = fields.Many2many('ir.attachment', 'inspection_attachment_ids',
                                             string='Inspection Attachments')
    inspection_target_date = fields.Datetime(string='Inspection Target Date')
    inspection_actual_date = fields.Datetime(string='Inspection Actual Date')
    inspection_delay = fields.Float(string='Inspection Delay', compute='get_time_delay')

    # High Seas
    seas_attachment = fields.Many2many('ir.attachment', 'seas_attachment_ids',
                                       string='High Seas Attachments')
    seas_target_date = fields.Datetime(string='High Seas Target Date')
    seas_actual_date = fields.Datetime(string='Transit Landing Date')
    seas_delay = fields.Float(string='High Seas Delay', compute='get_time_delay')
    fright_agent = fields.Many2one('res.partner', string='Fright Agent')

    # Clearance
    clearance_attachment = fields.Many2many('ir.attachment', 'clearance_attachment_ids',
                                            string='Clearance Attachments')
    clearance_target_date = fields.Datetime(string='Clearance Target Date')
    clearance_actual_date = fields.Datetime(string='Clearance Actual Date')
    clearance_delay = fields.Float(string='Clearance Delay', compute='get_time_delay')

    # In Transit
    in_transit_attachment = fields.Many2many('ir.attachment', 'transit_attachment_ids',
                                             string='In Transit Attachments')
    in_transit_target_date = fields.Datetime(string='In Transit Target Date')
    in_transit_actual_date = fields.Datetime(string='In Transit Actual Date')
    transit_delay = fields.Float(string='In Transit Delay', compute='get_time_delay')

    # Landed Cost
    landed_cost_attachment = fields.Many2many('ir.attachment', 'landed_attachment_ids',
                                              string='Landed Cost Attachments')
    landed_cost_target_date = fields.Datetime(string='Landed Cost Target Date')
    landed_cost_actual_date = fields.Datetime(string='Landed Cost Actual Date')
    landed_delay = fields.Float(string='Landed Delay', compute='get_time_delay')

    sourcing_remarks = fields.Text(string='Sourcing Approval Remarks', tracking=True, readonly=True)
    costing_remarks = fields.Text(string='Costing Approval Remarks', tracking=True, readonly=True)
    # billing_ids = fields.One2many('account.move', 'bill_id', string='Bills')
    billing_ids = fields.One2many('account.move', 'bill_id', string='Bills', compute='_compute_billing_ids', )

    total_amount_billed = fields.Float(string='Total Amount', compute='get_total_amount_billed')
    total_return = fields.Float(string='Total Return', compute='get_total_return')
    balance_amount = fields.Float(string='Balance', compute='get_balance_amount')

    def get_time_delay(self):
        for record in self:
            if record.production_target_date and record.production_actual_date:
                record.production_delay = (record.production_actual_date - record.production_target_date).total_seconds() / 3600.0
            else:
                record.production_delay = 0.0
            if record.inspection_target_date and record.inspection_actual_date:
                record.inspection_delay = (record.inspection_actual_date - record.inspection_target_date).total_seconds() / 3600.0
            else:
                record.inspection_delay = 0.0
            if record.seas_target_date and record.seas_actual_date:

                record.seas_delay = (record.seas_actual_date - record.seas_target_date).total_seconds() / 3600.0
            else:
                record.seas_delay = 0.0
            if record.clearance_target_date and record.clearance_actual_date:
                record.clearance_delay = (record.clearance_actual_date - record.clearance_target_date).total_seconds() / 3600.0
            else:
                record.clearance_delay = 0.0
            if record.in_transit_target_date and record.in_transit_actual_date:
                record.transit_delay = (record.in_transit_actual_date - record.in_transit_target_date).total_seconds() / 3600.0
            else:
                record.transit_delay = 0.0
            if record.landed_cost_target_date and record.landed_cost_actual_date:
                record.landed_delay = (record.landed_cost_actual_date - record.landed_cost_target_date).total_seconds() / 3600.0
            else:
                record.landed_delay = 0.0


    def get_total_amount_billed(self):
        bills = self.env['account.move'].search([
            ('invoice_origin', '=', self.purchase_id.name),
            ('payment_state', '=', 'paid'), ('move_type', '=', 'in_refund')
        ])
        if self.billing_ids:
            for each in self.billing_ids:
                total_currency = [record.amount_total_in_currency_signed for record in self.billing_ids]
                sum_of_cost = sum(total_currency)
                self.total_amount_billed = sum_of_cost
        else:
            self.total_amount_billed = 0.00

    def get_total_return(self):
        bills = self.env['account.move'].search([
            ('invoice_origin', '=', self.purchase_id.name),
            ('state', '=', 'posted'),  ('move_type', '=', 'in_refund')
        ])
        if bills:
            for each in bills:
                total_currency = [record.amount_total_in_currency_signed for record in bills]
                sum_of_cost = sum(total_currency)
                self.total_return = sum_of_cost
        else:
            self.total_return = 0.00

    def get_balance_amount(self):
        for record in self:
            if record.total_amount_billed and record.total_return:
                paid = record.total_amount_billed - record.total_return
                balance = record.purchase_id.amount_total + paid
                record.balance_amount = balance
            else:
                record.balance_amount = 0.00

    @api.returns('self')
    def _default_stage(self):
        return self.env['import.stage'].search([], limit=1)

    # field itself
    stage_id = fields.Many2one('import.stage', string='Stage', ondelete='restrict', tracking=True,
                               group_expand='_read_group_stage_ids', default=_default_stage, copy=False)

    stage_name = fields.Char(string='Stages Name', related='stage_id.name')

    @api.model
    def _read_group_stage_ids(self, stages, domain, order):
        """ Read group customization in order to display all the stages in the
            kanban view, even if they are empty
        """
        stage_ids = stages._search([], order=order, access_rights_uid=SUPERUSER_ID)
        return stages.browse(stage_ids)

    def action_confirm(self):
        if self.stage_id.name == 'Sourcing':
            self.state = 'opo'
            next_stage = self.env['import.stage'].search([('name', '=', 'Sourcing Approval')])
            self.stage_id = next_stage.id
            self.name = self.env['ir.sequence'].next_by_code('tracking.reference')
            template = self.env.ref('import_tracking.import_tracking_mail_template')
            email_body = f'Dear Managing Director,<br>' \
                         f'Kindly note that a sourcing for <strong>{self.title}</strong> import, ' \
                         f'(Ref: <strong>{self.name}</strong>), ' \
                         f'has been sent to you for approval.<br>' \
                         f'Please click this link to approve or reject the sourcing <br>' \
                         f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=import.tracking'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'niraj@neiltd.com',
                            # 'email_to': self.employee_id.personal_email,
                            'subject': f'Import Sourcing Approval Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif self.stage_id.name == 'Sourcing Approval':
            if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
                return {
                    'name': 'Approve Sourcing',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'import.approval.wizard',
                    'target': 'new',
                    'context': {
                        'sourcing_id': self.id,
                    },
                }
            else:
                raise ValidationError('Are you sure you are the MD??')
        elif self.stage_id.name == 'OPO':
            next_stage = self.env['import.stage'].search([('name', '=', 'Import Declaration')])
            self.stage_id = next_stage.id
            template = self.env.ref('import_tracking.import_tracking_mail_template')
            email_body = (
                f"Dear Procurement Manager,<br><br>"
                f"We are pleased to inform you that the import of <strong>{self.title}</strong> (Ref: <strong>{self.name}</strong>) "
                f"has progressed to the <strong>{self.stage_id.name}</strong> stage.<br><br>"
                f"We kindly request you to upload the required documents at your earliest convenience.<br><br>"
                f"For more information, please click on the following link:<br>"
                f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
                f"More Information</a><br><br>"
                )
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'procurement@neiltd.com',
                            'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                            'subject': f'Import Tracking Notification',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif self.stage_id.name == 'Import Declaration':
            next_stage = self.env['import.stage'].search([('name', '=', 'Advance Payment')])
            self.stage_id = next_stage.id
            template = self.env.ref('import_tracking.import_tracking_mail_template')
            email_body = (
                f"Dear Procurement Manager,<br><br>"
                f"We are pleased to inform you that the import of <strong>{self.title}</strong> (Ref: <strong>{self.name}</strong>) "
                f"has progressed to the <strong>{self.stage_id.name}</strong> stage.<br><br>"
                f"We kindly request you to upload the required documents at your earliest convenience.<br><br>"
                f"For more information, please click on the following link:<br>"
                f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
                f"More Information</a><br><br>"
            )
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'procurement@neiltd.com',
                            'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                            'subject': f'Import Tracking Notification',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif self.stage_id.name == 'Advance Payment':
            next_stage = self.env['import.stage'].search([('name', '=', 'Production')])
            self.stage_id = next_stage.id
            if not self.advance_payment_attachment:
                raise ValidationError('Please attach payment attachments')
            template = self.env.ref('import_tracking.import_tracking_mail_template')
            email_body = (
                f"Dear Procurement Manager,<br><br>"
                f"We are pleased to inform you that the import of <strong>{self.title}</strong> (Ref: <strong>{self.name}</strong>) "
                f"has progressed to the <strong>{self.stage_id.name}</strong> stage.<br><br>"
                f"We kindly request you to upload the required documents at your earliest convenience.<br><br>"
                f"For more information, please click on the following link:<br>"
                f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
                f"More Information</a><br><br>"
            )
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'procurement@neiltd.com',
                            'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                            'subject': f'Import Tracking Notification',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif self.stage_id.name == 'Production':
            next_stage = self.env['import.stage'].search([('name', '=', 'Inspection & Packaging')])
            self.stage_id = next_stage.id
            # if not self.production_target_date or not self.production_actual_date:
            #     raise ValidationError('Please set the target and the actual dates')
            template = self.env.ref('import_tracking.import_tracking_mail_template')
            email_body = (
                f"Dear Procurement Manager,<br><br>"
                f"We are pleased to inform you that the import of <strong>{self.title}</strong> (Ref: <strong>{self.name}</strong>) "
                f"has progressed to the <strong>{self.stage_id.name}</strong> stage.<br><br>"
                f"We kindly request you to upload the required documents at your earliest convenience.<br><br>"
                f"For more information, please click on the following link:<br>"
                f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
                f"More Information</a><br><br>"
            )
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'procurement@neiltd.com',
                            'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                            'subject': f'Import Tracking Notification',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif self.stage_id.name == 'Inspection & Packaging':
            next_stage = self.env['import.stage'].search([('name', '=', 'High Seas')])
            self.stage_id = next_stage.id
            if not self.inspection_attachment:
                raise ValidationError('No Inspection attachments attached')
            template = self.env.ref('import_tracking.import_tracking_mail_template')
            email_body = (
                f"Dear Procurement Manager,<br><br>"
                f"We are pleased to inform you that the import of <strong>{self.title}</strong> (Ref: <strong>{self.name}</strong>) "
                f"has progressed to the <strong>{self.stage_id.name}</strong> stage.<br><br>"
                f"We kindly request you to upload the required documents at your earliest convenience.<br><br>"
                f"For more information, please click on the following link:<br>"
                f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
                f"More Information</a><br><br>"
            )
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'procurement@neiltd.com',
                            'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                            'subject': f'Import Tracking Notification',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif self.stage_id.name == 'High Seas':
            next_stage = self.env['import.stage'].search([('name', '=', 'Clearance')])
            self.stage_id = next_stage.id
            if not self.seas_attachment:
                raise ValidationError('No high seas attachment')
            template = self.env.ref('import_tracking.import_tracking_mail_template')
            email_body = (
                f"Dear Procurement Manager,<br><br>"
                f"We are pleased to inform you that the import of <strong>{self.title}</strong> (Ref: <strong>{self.name}</strong>) "
                f"has progressed to the <strong>{self.stage_id.name}</strong> stage.<br><br>"
                f"We kindly request you to upload the required documents at your earliest convenience.<br><br>"
                f"For more information, please click on the following link:<br>"
                f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
                f"More Information</a><br><br>"
            )
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'procurement@neiltd.com',
                            'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                            'subject': f'Import Tracking Notification',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif self.stage_id.name == 'Clearance':
            next_stage = self.env['import.stage'].search([('name', '=', 'In Transit To Premises')])
            self.stage_id = next_stage.id
            if not self.clearance_attachment:
                raise ValidationError('Did you attach clearance attachments?')
            template = self.env.ref('import_tracking.import_tracking_mail_template')
            email_body = (
                f"Dear Procurement Manager,<br><br>"
                f"We are pleased to inform you that the import of <strong>{self.title}</strong> (Ref: <strong>{self.name}</strong>) "
                f"has progressed to the <strong>{self.stage_id.name}</strong> stage.<br><br>"
                f"We kindly request you to upload the required documents at your earliest convenience.<br><br>"
                f"For more information, please click on the following link:<br>"
                f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
                f"More Information</a><br><br>"
            )
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'procurement@neiltd.com',
                            'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                            'subject': f'Import Tracking Notification',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif self.stage_id.name == 'In Transit To Premises':
            next_stage = self.env['import.stage'].search([('name', '=', 'Landed Cost')])
            self.stage_id = next_stage.id
            template = self.env.ref('import_tracking.import_tracking_mail_template')
            email_body = (
                f"Dear Procurement Manager,<br><br>"
                f"We are pleased to inform you that the import of <strong>{self.title}</strong> (Ref: <strong>{self.name}</strong>) "
                f"has progressed to the <strong>{self.stage_id.name}</strong> stage.<br><br>"
                f"We kindly request you to upload the required documents at your earliest convenience.<br><br>"
                f"For more information, please click on the following link:<br>"
                f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
                f"More Information</a><br><br>"
            )
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'procurement@neiltd.com',
                            'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                            'subject': f'Import Tracking Notification',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif self.stage_id.name == 'Landed Cost':
            next_stage = self.env['import.stage'].search([('name', '=', 'Cost Approval')])
            self.stage_id = next_stage.id
            if not self.landed_cost_attachment:
                raise ValidationError('Please attach costing attachment')
            template = self.env.ref('import_tracking.import_tracking_mail_template')
            email_body = (
                f"Dear Managing Director,<br><br>"
                f"Please be informed that the final costing for the import of <strong>{self.title}</strong> "
                f"(Reference Number: <strong>{self.name}</strong>) has been submitted for your approval.<br><br>"
                f"For more details and to review the request, please click the link below:<br>"
                f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
                f"View and Approve</a><br><br>"
            )
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'niraj@neiltd.com',
                            'subject': f'Final Costing Approval Request',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif self.stage_id.name == 'Cost Approval':
            if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
                return {
                    'name': 'Approve Costing',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'import.approval.wizard',
                    'target': 'new',
                    'context': {
                        'sourcing_id': self.id,
                    },
                }
            else:
                raise ValidationError('Make effort to get to MDs level. Keep on going!!! ')

    def action_sourcing_approval_effect(self):
        next_stage = self.env['import.stage'].search([('name', '=', 'OPO')])
        self.stage_id = next_stage.id
        template = self.env.ref('import_tracking.import_tracking_mail_template')
        email_body = (
            f"Dear Procurement Manager,<br><br>"
            f"We are pleased to inform you that the sourcing for <strong>{self.title}</strong> "
            f"(Reference: <strong>{self.name}</strong>) has been approved.<br><br>"
            f"<strong>Approval Comments:</strong> {self.sourcing_remarks}<br><br>"
            f"For more details, please click the link below:<br>"
            f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
            f"View Details</a><br><br>"
        )
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'procurement@neiltd.com',
                        'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                        'subject': f'Import Sourcing Approved',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def action_sourcing_rejection_effect(self):
        next_stage = self.env['import.stage'].search([('name', '=', 'Sourcing')])
        self.stage_id = next_stage.id
        template = self.env.ref('import_tracking.import_tracking_mail_template')
        email_body = (
            f"Dear Procurement Manager,<br><br>"
            f"We regret to inform you that the sourcing for <strong>{self.title}</strong> "
            f"(Reference: <strong>{self.name}</strong>) has been rejected.<br><br>"
            f"<strong>Rejection Comments:</strong> {self.sourcing_remarks}<br><br>"
            f"For more details, please click the link below:<br>"
            f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
            f"View Details</a><br><br>"
        )

        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'procurement@neiltd.com',
                        'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                        'subject': f'Import Sourcing Rejected',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def action_approve_final_costin(self):
        next_stage = self.env['import.stage'].search([('name', '=', 'Closed')])
        self.stage_id = next_stage.id
        template = self.env.ref('import_tracking.import_tracking_mail_template')
        email_body = (
            f"Dear Procurement Manager,<br><br>"
            f"We are pleased to inform you that the costing for <strong>{self.title}</strong> "
            f"(Reference: <strong>{self.name}</strong>) has been approved.<br><br>"
            f"<strong>Approval Comments:</strong> {self.costing_remarks}<br><br>"
            f"For more details, please click the link below:<br>"
            f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
            f"View Details</a><br><br>"
        )
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'procurement@neiltd.com',
                        'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                        'subject': f'Final Costing Approved',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def action_final_costing_rejection_effect(self):
        next_stage = self.env['import.stage'].search([('name', '=', 'Landed Cost')])
        self.stage_id = next_stage.id
        template = self.env.ref('import_tracking.import_tracking_mail_template')
        email_body = (
            f"Dear Procurement Manager,<br><br>"
            f"We regret to inform you that the costing for <strong>{self.title}</strong> "
            f"(Reference: <strong>{self.name}</strong>) has been rejected.<br><br>"
            f"<strong>Rejection Comments:</strong> {self.costing_remarks}<br><br>"
            f"For more details, please click the link below:<br>"
            f"<a href='https://odoo.neiltd.com/web#id={self.id}&view_type=form&model=import.tracking'>"
            f"View Details</a><br><br>"
        )
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'procurement@neiltd.com',
                        'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                        'subject': f'Final Costing Rejected',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    @api.depends('name', 'purchase_id.name')
    def _compute_billing_ids(self):
        for record in self:
            if record.purchase_id:
                bills = self.env['account.move'].search([
                    ('invoice_origin', '=', record.purchase_id.name),
                    ('state', '=', 'posted')
                ])
                record.billing_ids = bills
            else:
                record.billing_ids = None

    def send_the_reminder_email(self):
        import_in_progress = self.env['import.tracking'].search([('stage_name', '!=', 'Closed')])
        for each in import_in_progress:
            if each.stage_id.name == 'Production' and each.production_target_date <= datetime.now() + timedelta(days=2):
                template = self.env.ref('import_tracking.import_tracking_mail_template')
                email_body = (
                    f"Dear Procurement Manager,<br><br>"
                    f"Please be informed that the import of <strong>{each.title}</strong> (Reference: <strong>{each.name}</strong>) "
                    f"is currently at the <strong>{each.stage_id.name}</strong> stage.<br><br>"
                    f"<strong>Target Deadline:</strong> {self.production_target_date.strftime('%d-%m-%Y')}<br><br>"
                    f"We kindly request you to upload the required documents at your earliest convenience"
                    f" to ensure timely progress.<br><br>"
                    f"For more information, please click the link below:<br>"
                    f"<a href='https://odoo.neiltd.com/web#id={each.id}&view_type=form&model=import.tracking'>"
                    f"View Details</a><br><br>"
                )
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'procurement@neiltd.com',
                                'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                                'subject': f'Import Tracking Notification',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
            elif each.stage_id.name == 'Inspection & Packaging' and each.inspection_target_date <= datetime.now() + timedelta(days=2):
                template = self.env.ref('import_tracking.import_tracking_mail_template')
                email_body = (
                    f"Dear Procurement Manager,<br><br>"
                    f"Please be informed that the import of <strong>{each.title}</strong> (Reference: <strong>{each.name}</strong>) "
                    f"is currently at the <strong>{each.stage_id.name}</strong> stage.<br><br>"
                    f"<strong>Target Deadline:</strong> {self.inspection_target_date.strftime('%d-%m-%Y')}<br><br>"
                    f"We kindly request you to upload the required documents at your earliest convenience"
                    f" to ensure timely progress.<br><br>"
                    f"For more information, please click the link below:<br>"
                    f"<a href='https://odoo.neiltd.com/web#id={each.id}&view_type=form&model=import.tracking'>"
                    f"View Details</a><br><br>"
                )
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'procurement@neiltd.com',
                                'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                                'subject': f'Import Tracking Notification',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
            elif each.stage_id.name == 'High Seas' and each.seas_target_date <= datetime.now() + timedelta(days=2):
                template = self.env.ref('import_tracking.import_tracking_mail_template')
                email_body = (
                    f"Dear Procurement Manager,<br><br>"
                    f"Please be informed that the import of <strong>{each.title}</strong> (Reference: <strong>{each.name}</strong>) "
                    f"is currently at the <strong>{each.stage_id.name}</strong> stage.<br><br>"
                    f"<strong>Target Deadline:</strong> {self.seas_target_date.strftime('%d-%m-%Y')}<br><br>"
                    f"We kindly request you to upload the required documents at your earliest convenience"
                    f" to ensure timely progress.<br><br>"
                    f"For more information, please click the link below:<br>"
                    f"<a href='https://odoo.neiltd.com/web#id={each.id}&view_type=form&model=import.tracking'>"
                    f"View Details</a><br><br>"
                )
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'procurement@neiltd.com',
                                'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                                'subject': f'Import Tracking Notification',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
            elif each.stage_id.name == 'Clearance' and each.clearance_target_date <= datetime.now() + timedelta(days=2):
                template = self.env.ref('import_tracking.import_tracking_mail_template')
                email_body = (
                    f"Dear Procurement Manager,<br><br>"
                    f"Please be informed that the import of <strong>{each.title}</strong> (Reference: <strong>{each.name}</strong>) "
                    f"is currently at the <strong>{each.stage_id.name}</strong> stage.<br><br>"
                    f"<strong>Target Deadline:</strong> {self.clearance_target_date.strftime('%d-%m-%Y')}<br><br>"
                    f"We kindly request you to upload the required documents at your earliest convenience"
                    f" to ensure timely progress.<br><br>"
                    f"For more information, please click the link below:<br>"
                    f"<a href='https://odoo.neiltd.com/web#id={each.id}&view_type=form&model=import.tracking'>"
                    f"View Details</a><br><br>"
                )
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'procurement@neiltd.com',
                                'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                                'subject': f'Import Tracking Notification',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
            elif each.stage_id.name == 'In Transit To Premises' and each.in_transit_target_date <= datetime.now() + timedelta(days=2):
                template = self.env.ref('import_tracking.import_tracking_mail_template')
                email_body = (
                    f"Dear Procurement Manager,<br><br>"
                    f"Please be informed that the import of <strong>{each.title}</strong> (Reference: <strong>{each.name}</strong>) "
                    f"is currently at the <strong>{each.stage_id.name}</strong> stage.<br><br>"
                    f"<strong>Target Deadline:</strong> {self.in_transit_target_date.strftime('%d-%m-%Y')}<br><br>"
                    f"We kindly request you to upload the required documents at your earliest convenience"
                    f" to ensure timely progress.<br><br>"
                    f"For more information, please click the link below:<br>"
                    f"<a href='https://odoo.neiltd.com/web#id={each.id}&view_type=form&model=import.tracking'>"
                    f"View Details</a><br><br>"
                )
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'procurement@neiltd.com',
                                'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                                'subject': f'Import Tracking Notification',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
            elif each.stage_id.name == 'Landed Cost' and each.landed_cost_target_date <= datetime.now() + timedelta(days=2):
                template = self.env.ref('import_tracking.import_tracking_mail_template')
                email_body = (
                    f"Dear Procurement Manager,<br><br>"
                    f"Please be informed that the import of <strong>{each.title}</strong> (Reference: <strong>{each.name}</strong>) "
                    f"is currently at the <strong>{each.stage_id.name}</strong> stage.<br><br>"
                    f"<strong>Target Deadline:</strong> {self.landed_cost_target_date.strftime('%d-%m-%Y')}<br><br>"
                    f"We kindly request you to upload the required documents at your earliest convenience"
                    f" to ensure timely progress.<br><br>"
                    f"For more information, please click the link below:<br>"
                    f"<a href='https://odoo.neiltd.com/web#id={each.id}&view_type=form&model=import.tracking'>"
                    f"View Details</a><br><br>"
                )
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'procurement@neiltd.com',
                                'email_cc': 'accounts02@neiltd.com, accounts03@neiltd.com, accounts04@neiltd.com',
                                'subject': f'Import Tracking Notification',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)


class Platform(models.Model):
    _name = 'platform'
    _description = 'Import Tracking Platforms'
    _rec_name = 'name'

    name = fields.Char(string='Platform Name')
    vendor = fields.Many2one('res.partner', string='Vendor')


class InheritAccountMove(models.Model):
    _inherit = 'account.move'

    bill_id = fields.Many2one('import.tracking', string='Billing')


