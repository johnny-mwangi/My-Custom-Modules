from odoo import fields, models, api, _
from datetime import date, datetime, timedelta
from odoo.exceptions import ValidationError, AccessError, UserError
from ..models import codes


class AddCorrectiveActionWizard(models.TransientModel):
    _name = 'add.corrective.action.wizard'
    _description = 'Raise a corrective action'

    issued_by = fields.Many2one('hr.employee', string="Issued By:")
    issued_to = fields.Many2one('hr.employee', string="Issued To:")
    date_issued = fields.Date(string="Date Issued", default=date.today(), required=True)
    issued_department = fields.Many2one('hr.department', string="Associated Department",
                                        related='issued_to.department_id', store=True,
                                        compute='issued_dep')
    nc = fields.Text(string="Non Conformity", required=True)
    nc_description = fields.Text(string="Description of Non-Conformity", required=True)
    fp_date = fields.Date(string="Follow up Date", compute='followup_date', store=True)
    ncr_no = fields.Char(string="NCR-No", required=True, copy=False, readonly=True, default=lambda self: _('New'))
    attachment = fields.Binary(string="Attachment", attachment=True, readonly=True)
    att_filename = fields.Char('Name of File', readonly=True)

    def raise_nc(self):
        self.ensure_one()
        corr_vals = {
            'issued_by': self.issued_by.id,
            'issued_to': self.issued_to.id,
            'issued_department': self.issued_department.id,
            'date_issued': self.date_issued,
            'nc': self.nc,
            'nc_description': self.nc_description,
            'fp_date': self.fp_date,
            'ncr_no': self.ncr_no,
            'att_evidence': self.attachment,
            'evi_filename': self.att_filename
        }
        email_to = [self.issued_by.work_email, self.issued_to.work_email, 'info@neiltd.com']
        template = self.env.ref('corrective_action_request.corrective_action_request_raised_emails_template')
        subject = f'Corrective action for {self.nc} approved by MR'
        body = f'To {self.issued_by.work_email}, </br>' \
               f'Please note that the corrective action request {self.nc} has been raised by {self.issued_by.name}' \
               f'with the following comments:</br> {self.nc_description}.</br>' \
               f'For further info follow the link below <br>' \
               f'https://odoo.neiltd.com' \
               f'<br>Regards,<br>{self.issued_by.name}'
        self.env['corrective.action'].create(corr_vals)
        template.write({'email_to': email_to,
                        'subject': subject,
                        'body_html': body})

    @api.depends('issued_to')
    @api.onchange('issued_to')
    def issued_dep(self):
        for record in self:
            if record.issued_to:
                record.issued_department = record.issued_to.department_id
            else:
                record.issued_department = False

    @api.onchange('issued_to')
    def followup_date(self):
        for record in self:
            if record.issued_to:
                record.fp_date = date.today() + timedelta(days=21)
            else:
                record.fp_date = False


class ImmCorrectiveActionWizard(models.TransientModel):
    _name = 'immediate.corrective.action.wizard'
    _description = 'Record immediate action taken'

    im_action = fields.Text(string="Correction")
    pin = fields.Char('ID Number')
    im_action_date = fields.Date(string="Date Of Correction")
    nc_id = fields.Many2one('corrective.action', invisible=True)
    root_cause_analysis = fields.Text(string='Root Cause Analysis')

    @api.model
    def default_get(self, fields):
        defaults = super(ImmCorrectiveActionWizard, self).default_get(fields)
        active_nc = self.env['corrective.action'].browse(self._context.get('active_id'))

        if active_nc:
            defaults.update({
                'nc_id': active_nc.id
            })
        return defaults

    def update_nc(self):
        if self.nc_id.issued_to.identification_id == self.pin:
            self.nc_id.write({
                'im_action': self.im_action,
                'im_action_date': fields.datetime.now(),
                'nc_status': 'I'
            })

        else:
            raise ValidationError('This NC Was not issued to you or you have entered wrong ID number!!')

    def update_nc_root(self):
        if self.nc_id.issued_to.identification_id == self.pin:
            self.nc_id.write({
                'root_cause_analysis': self.root_cause_analysis,
                'rt_analysis': self.root_cause_analysis,
                'nc_status': 'immediate'
            })
            return {'type': 'ir.actions.act_window_close'}
        else:
            raise ValidationError('This NC Was not issued to you or you have entered wrong ID number!!')


class FillCorrectiveActionWizard(models.TransientModel):
    _name = 'fill.corrective.action.wizard'
    _description = 'Keep every corrective action stored'

    cr_action = fields.Text(string="Corrective Action")
    cr_action_date = fields.Date(string="Date Corrective Action Taken", default=datetime.now())
    rt_analysis = fields.Text(string="Root Cause Analysis")
    nc_id = fields.Many2one('corrective.action', invisible=True)
    pin = fields.Char('ID Number')

    @api.model
    def default_get(self, fields):
        defaults = super(FillCorrectiveActionWizard, self).default_get(fields)
        active_nc = self.env['corrective.action'].browse(self._context.get('active_id'))

        if active_nc:
            defaults.update({
                'nc_id': active_nc.id
            })
        return defaults

    def update_nc(self):
        if self.nc_id.issued_to.identification_id == self.pin:
            # Update NC Status
            self.nc_id.write({
                'cr_action': self.cr_action,
                'cr_action_date': self.cr_action_date,
                # 'rt_analysis': self.rt_analysis,
                'nc_status': 'P'
            })

            # Write Email
            active_nc = self.env['corrective.action'].browse(self._context.get('active_id'))
            email_to = [self.nc_id.issued_by.work_email, self.nc_id.issued_department.manager_id.work_email,
                        "ims@neiltd.com"]
            template = self.env.ref('corrective_action_request.corrective_action_request_corrected_emails_template')
            subject = f'Corrective action completed for {active_nc.nc}'
            body = f'To MR, </br>' \
                   f'Please note that a corrective action request has been completed for nc: {self.nc_id.nc}' \
                   f'Click the link below for further information<br>' \
                   f'https://odoo.neiltd.com/web#id={active_nc.id}&view_type=form&model=corrective.action' \
                   f'<br>Regards,<br>{self.env.user.name}'
            template.write({'email_to': email_to,
                            'subject': subject,
                            'body_html': body})
            template.send_mail(active_nc.id, force_send=True)
            return {
                'name': 'Powder Sample Development',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'corrective.action',
            }
        else:
            raise ValidationError('This NC Was not issued to you or you have entered wrong ID number!!')


class MrCorrectiveAction(models.TransientModel):
    _name = 'mr.corrective.action.wizard'
    _description = 'Approve or reject corrective action'

    ass_mr = fields.Many2one('hr.employee', string="MR")
    ass_mr_remarks = fields.Text(string="MR Remarks")
    mr_app_date = fields.Date(string="Close Date", readonly=True)
    nc_id = fields.Many2one('corrective.action', invisible=True)

    def approve_nc(self):
        active_nc = self.env['corrective.action'].browse(self._context.get('active_id'))
        email_to = [self.nc_id.issued_by.work_email, self.nc_id.issued_department.manager_id.work_email,
                    self.nc_id.issued_to.work_email]
        template = self.env.ref('corrective_action_request.corrective_action_request_mr_emails_template')
        subject = f'Corrective action for {active_nc.nc} approved by MR'
        body = f'To {active_nc.issued_by.name}, </br>' \
               f'Please note that the corrective action request {self.nc_id.nc} has been approved by MR ' \
               f'with the following comments:</br> {self.ass_mr_remarks}.</br>' \
               f'Click the link below for further information <br>' \
               f'https://odoo.neiltd.com/web#id={active_nc.id}&view_type=form&model=corrective.action' \
               f'<br>Regards,<br>{self.env.user.name}'
        self.nc_id.write({
            'ass_mr': self.ass_mr.id,
            'ass_mr_remarks': self.ass_mr_remarks,
            'mr_app_date': datetime.now(),
            'nc_status': 'C'
        })
        template.write({'email_to': email_to,
                        'subject': subject,
                        'body_html': body})
        template.send_mail(active_nc.id, force_send=True)
        return {
            'name': 'Powder Sample Development',
            'type': 'ir.actions.act_window',
            'view_mode': 'kanban,tree,form',
            'res_model': 'corrective.action',
        }

    def reject_nc(self):
        active_nc = self.env['corrective.action'].browse(self._context.get('active_id'))
        email_to = [self.nc_id.issued_by.work_email, self.nc_id.issued_department.manager_id.work_email,
                    self.nc_id.issued_to.work_email]
        template = self.env.ref('corrective_action_request.corrective_action_request_mr_emails_template')
        subject = f'Corrective action for {active_nc.nc} rejected by MR'
        body = f'To {active_nc.issued_to.name}, </br>' \
               f'Please note that the corrective action request {self.nc_id.nc} has been rejected by MR {self.env.user.name}' \
               f'with the following comments:</br> {self.ass_mr_remarks}.</br>' \
               f'Click the link below for further information <br>' \
               f'https://odoo.neiltd.com/web#id={active_nc.id}&view_type=form&model=corrective.action' \
               f'<br>Regards,<br>{self.ass_mr.name}'
        self.nc_id.write({
            'ass_mr': self.ass_mr.id,
            'ass_mr_remarks': self.ass_mr_remarks,
            'mr_app_date': datetime.now(),
            'nc_status': 'R'
        })
        template.write({'email_to': email_to,
                        'subject': subject,
                        'body_html': body})
        template.send_mail(active_nc.id, force_send=True)
        # self.env['corrective.action.log'].create(app_logs)
        return {
            'name': 'Powder Sample Development',
            'type': 'ir.actions.act_window',
            'view_mode': 'kanban,tree,form',
            'res_model': 'corrective.action',
        }

    def terminate_nc(self):
        active_nc = self.env['corrective.action'].browse(self._context.get('active_id'))
        email_to = [self.nc_id.issued_by.work_email, self.nc_id.issued_department.manager_id.work_email,
                    self.nc_id.issued_to.work_email]
        template = self.env.ref('corrective_action_request.corrective_action_request_mr_emails_template')
        subject = f'Corrective action for {active_nc.nc} terminated by MR'
        body = f'To {active_nc.issued_by.name}, </br>' \
               f'Please note that the corrective action request {self.nc_id.nc} has been terminated by MR' \
               f'with the following comments:</br> {self.ass_mr_remarks}.</br>' \
               f'For further info follow the link below <br>' \
               f'https://odoo.neiltd.com/web#id={active_nc.id}&view_type=form&model=corrective.action' \
               f'<br>Regards,<br>{self.env.user.name}'

        self.nc_id.write({
            'ass_mr': self.ass_mr.id,
            'ass_mr_remarks': self.ass_mr_remarks,
            'mr_app_date': datetime.now(),
            'nc_status': 'T'
        })

        template.write({'email_to': email_to,
                        'subject': subject,
                        'body_html': body})
        template.send_mail(active_nc.id, force_send=True)
        # self.env['corrective.action.log'].create(app_logs)
        return {
            'name': 'Powder Sample Development',
            'type': 'ir.actions.act_window',
            'view_mode': 'kanban,tree,form',
            'res_model': 'corrective.action',
        }
