from odoo import fields, models, api, _
from datetime import date, timedelta, datetime
from odoo.exceptions import ValidationError, AccessError, UserError
from . import codes


class CorrectiveAction(models.Model):
    _name = "corrective.action"
    _description = "Manage corrective actions"
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'ncr_no'
    _order = "id desc"

    issued_by = fields.Many2one('hr.employee', string="Issued By:")
    issued_to = fields.Many2one('hr.employee', string="Issued To:")
    issued_department = fields.Many2one('hr.department', string="Associated Department",
                                        related='issued_to.department_id', store=True,
                                        compute='issued_dep')
    date_issued = fields.Date(string="Date Issued", default=date.today(), required=True)
    nc = fields.Text(string="Non Conformity", required=True, tracking=True)
    nc_description = fields.Text(string="Description of Non-Conformity", required=False)
    fp_date = fields.Datetime(string="Follow up Date")
    # att_evidence_ids = fields.Many2one('corrective.action.attachments', string="Attachments")
    im_action = fields.Text(string="Correction")
    im_action_date = fields.Date(string="Correction Date")
    cr_action = fields.Text(string="Corrective Action", tracking=True)
    cr_action_date = fields.Date(string="Date Corrective Action Taken")
    rt_analysis = fields.Text(string="Root Cause Analysis", tracking=True)
    ass_mr = fields.Many2one('hr.employee', string="Ass. MR")
    ass_mr_remarks = fields.Text(string="Ass. MR Remarks", tracking=True)
    mr_app_date = fields.Date(string="Close Date", readonly=True)
    nc_status = fields.Selection([('D', 'Draft'), ('R', 'Root Cause'), ('root', 'Root Cause'),
                                  ('immediate', 'Correction'),
                                  ('I', 'Pending Corrective Action'),
                                  ('P', 'MR Verification'), ('C', 'Closed'), ('T', 'Terminated')],
                                 string="Status", required=True, readonly=True, default='D', tracking=True)
    ncr_no = fields.Char(string="NCR-No", copy=False, readonly=True)
    # My addons
    issuing_to = fields.Selection([('one', 'One Employee'), ('multiple', 'Multiple Employees')], default='one')
    multiple_employees = fields.Many2many('hr.employee', string='Issued To')
    root_cause_analysis = fields.Text(string='Root Cause Analysis', readonly=True)
    car_attachment = fields.Binary(string='Attachment')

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
                record.fp_date = datetime.now() + timedelta(days=2)
            else:
                record.fp_date = False

    def update_corrective_action(self):
        st = self.nc_status
        active_nc = self.env['corrective.action'].browse(self._context.get('active_id'))
        qhse_dep = self.env['hr.department'].search([('name', '=', "HR, ADMIN & QHSE")])

        # qhse_emp = self.env['hr.employee'].search([('department_id', '=', qhse_dep.id)])

        qhse_user = self.env['user.employee.department'].search([
            ('user', '=',  self.env.uid),
            ('department', '=', qhse_dep.id)
        ])

        accepted_user = self.env['user.employee.department'].search([
            ('user', '=',  self.env.uid),
            ('department', '=', self.issued_department.id)
        ])

        print(f'nc: {active_nc.nc} <br> user: {accepted_user} '
              f'<br> qhse department {qhse_dep.name} '
              f'<br> qhse user{qhse_user} ')
        if st == 'D':
            self.ncr_no = self.env['ir.sequence'].next_by_code('corrective.action.sequence')
            if self.issuing_to == 'one':
                self.write({
                    'nc_status': 'R'
                })

                # email_to = ,
                template = self.env.ref('corrective_action_request.corrective_action_request_raised_emails_template')
                subject = f'Corrective action issued for {self.nc}'
                body = f'To {self.issued_to.name}, <br>' \
                       f'Please note that the corrective action request: {self.nc} has been raised by {self.issued_by.name}' \
                       f'.</br>' \
                       f'For further information, please follow the link below <br>' \
                       f'https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=corrective.action' \
                       f'<br>Regards,<br>{self.issued_by.name}'
                template.write({'email_to': ','.join([self.issued_to.work_email, self.issued_by.work_email]),
                                'email_cc': self.issued_to.parent_id.work_email,
                                'subject': subject,
                                'body_html': body})
                template.send_mail(self.id, force_send=True)
                return {
                    'name': 'Powder Sample Development',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'kanban,tree,form',
                    'res_model': 'corrective.action',
                }
            else:
                self.write({
                    'nc_status': 'R'
                })
        elif st == 'R':
            # self.write({'nc_status': 'root'})
            appro_view = self.env.ref('corrective_action_request.add_root_cause_analysis')
            return {
                'name': 'Submit Root Cause Analysis Taken For Non-Conformity',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'immediate.corrective.action.wizard',
                'views': [(appro_view.id, 'form')],
                'target': 'new',
                'context': {
                    'default_nc_id': self.id
                }
            }
        elif st == 'immediate':
                appro_view = self.env.ref('corrective_action_request.add_immediate_action_wizard_form')
                return {
                    'name': 'Submit Correction Non-Conformity',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'immediate.corrective.action.wizard',
                    'views': [(appro_view.id, 'form')],
                    'target': 'new',
                    'context': {
                        'default_nc_id': self.id
                    }
                }
        elif st == 'I':
                appro_view = self.env.ref('corrective_action_request.fill_corrective_action_wizard_form')
                return {
                    'name': 'Corrective Action Taken For Non-Conformity',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'fill.corrective.action.wizard',
                    'views': [(appro_view.id, 'form')],
                    'target': 'new',
                    'context': {
                        'default_nc_id': self.id
                    }
                }
        else:
            if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'rakhi@neiltd.com':
                appro_view = self.env.ref('corrective_action_request.app_nc_action_wizard_form')
                return {
                    'name': 'Review Corrective Action Taken For Non-Conformity',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'mr.corrective.action.wizard',
                    'views': [(appro_view.id, 'form')],
                    'target': 'new',
                    'context': {
                        'default_nc_id': self.id
                    }
                }
            else:
                raise AccessError("Only members of the QHSE Department can review corrective action")

    def name_get(self):
        my_cr_name = []
        for rec in self:
            cr_name = f'{rec.ncr_no}:{rec.nc}'
            my_cr_name.append((rec.id, cr_name))
        return my_cr_name

    def corrective_action_email(self):
        email_to = [self.issued_by.work_email, self.issued_to.work_email,
                    self.issued_department.manager_id.work_email, "ims@neiltd.com"]
        nc_mail_template = self.env.ref('corrective_action_request.corrective_action_request_raised_emails_template')
        nc_mail_template.write({
            'email_to': ', '.join(email_to),
            'subject': f'ICorrection for NC {self.nc}',
            'body_html': f'Dear {self.issued_by.name},</br>'
                         f'Kindly note bla blah'
                         f'Kind regards,<br>{self.env.user.name}'
        })
        nc_mail_template.send_mail(self, force_send=True)

    def check_corrective_action_follow_up_date(self):
        """Checks whether the corrective action is within the stated correction timeline,
        otherwise updates and sends reminders."""
        # ncs_pending_fp = self.search([('fp_date', '=<', fields.Date.today()),
        #                               ('nc_status', 'in', ['R', 'I', 'P'])])
        ncs_past_fp = self.search([('fp_date', '<', datetime.now()),
                                   ('nc_status', 'in', ['R', 'I', 'immediate'])])
        nc_mail_template = self.env.ref('corrective_action_request.corrective_action_request_raised_emails_template')
        for nc_past_fp in ncs_past_fp:
            nc_mail_stage = nc_past_fp.nc_status
            email_to = ['hr@neiltd.com, admin@neiltd.com']
            try:
                if nc_mail_stage == 'R':
                    nc_mail_template.write({
                        'email_to': 'hr@neiltd.com, admin@neiltd.com',
                        'email_cc': 'project@neiltd.com',
                        'subject': f'Correction for NC {nc_past_fp.nc}',
                        'body_html': f'Dear HR,<br>'
                                     f'Please note that a corrective action request for nc: {nc_past_fp.nc}'
                                     f' issued to {nc_past_fp.issued_to.name} has past the root cause analysis deadline.'
                                     f' <br>The deadline was set to be '
                                     f'{nc_past_fp.fp_date}.'
                                     f'It is crucial that this matter is addressed promptly to avoid any further delays'
                                     f' or complications.'
                                     f'<br>Kind regards,<br>{self.env.user.name}'
                    })
                    nc_mail_template.send_mail(self.id, force_send=True)
                elif nc_mail_stage == 'immediate':
                    nc_mail_template.write({
                        'email_to': 'hr@neiltd.com, admin@neiltd.com',
                        'email_cc': 'project@neiltd.com',
                        'subject': f'Corrective action past due date for NC {nc_past_fp.nc}',
                        'body_html': f'Dear HR,<br>'
                                     f'Please note that a corrective action request for nc: {nc_past_fp.nc}'
                                     f' issued to {nc_past_fp.issued_to.name} has past the correction deadline.'
                                     f' <br>The deadline was set to be '
                                     f'{nc_past_fp.fp_date}.'
                                     f'It is crucial that this matter is addressed promptly to avoid any further delays'
                                     f' or complications.'
                                     f'<br>Kind regards,<br>{self.env.user.name}'
                    })
                    nc_mail_template.send_mail(self.id, force_send=True)
                elif nc_mail_stage == 'I':
                    nc_mail_template.write({
                        'email_to': 'hr@neiltd.com, admin@neiltd.com',
                        'email_cc': 'project@neiltd.com',
                        'subject': f'Corrective action review past due date for NC {nc_past_fp.nc}',
                        'body_html': f'Dear HR,<br>'
                                     f'Please note that a corrective action request for nc: {nc_past_fp.nc}'
                                     f' issued to {nc_past_fp.issued_to.name} has past the corrective action analysis '
                                     f'deadline. <br>The deadline was set to be '
                                     f'{nc_past_fp.fp_date}.'
                                     f'It is crucial that this matter is addressed promptly to avoid any further delays'
                                     f' or complications.'
                                     f'<br>Kind regards,<br>{self.env.user.name}'
                    })
                    nc_mail_template.send_mail(self.id, force_send=True)
            except Exception as e:
                # print(f'{nc_past_fp.nc} failed to send email')
                pass

        # for nc_pending_fp in ncs_pending_fp:
        #     nc_mail_stage = nc_pending_fp.nc_status
        #     nc_mail_template = False
        #     try:
        #         self.corrective_action_email()
        #     except Exception as e:
        #         print(f'{nc_pending_fp.nc} failed to send email')


class UserEmployee(models.Model):
    _name = "user.employee.department"
    _description = "Keep track of what user is associated with which employee"

    user = fields.Many2one('res.users', string="Related account")
    employee = fields.Many2one('hr.employee', string="Employee")
    department = fields.Many2one('hr.department', related='employee.department_id', string="Department")

