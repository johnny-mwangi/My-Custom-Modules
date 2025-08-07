from odoo import models, fields, api
from datetime import datetime, timedelta

from odoo.exceptions import ValidationError
from odoo import http
from odoo.http import request


class EmployeeGatePass(models.Model):
    _name = 'employee.gate_pass'
    _description = 'Employee Gate Pass'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'gate_pass_number'
    _order = "id desc"

    employee_name = fields.Many2one(
        'hr.employee',
        string='Employee',
        required=True, tracking=True)
    gate_pass_number = fields.Char(string='Gate Pass Number', readonly=True)
    department = fields.Char(string='Department', related='employee_name.department_id.name')
    hod = fields.Char(string='Head of Department', related='employee_name.parent_id.name')
    head_of_dep = fields.Many2one('hr.employee', string='HOD', related='employee_name.parent_id')
    time_leave = fields.Datetime(string='Time of Leaving', required=True)
    is_hod_in = fields.Selection([('yes', 'Yes'), ('no', 'No')], string='Is HOD In?', required=True)
    coming_back = fields.Selection([('yes', 'Yes'), ('no', 'No')], string='Are you coming back?', required=True)
    reason_type = fields.Selection([('personal', 'Personal'), ('official', 'Official')], string='Purpose',
                                   required=True)
    purpose = fields.Text(string='Reason', required=True)
    status = fields.Selection([
        ('draft', 'New'),
        ('pending_hod_approval', 'Pending HOD Approval'),
        ('pending_hr_approval', 'Pending HR Approval'),
        ('pending_return', 'Pending Return'),
        ('approved', 'Closed'),
        ('rejected', 'Rejected'),
    ], string='Status', default='draft', tracking=True)
    time_returned = fields.Datetime(string='Time of Return', readonly=True)
    employee_user_id = fields.Many2one('res.users', string='Employee User', default=lambda self: self.env.user,
                                       track_visibility='onchange')
    hod_comments = fields.Text(string='HOD Comments', readonly=True, tracking=True)
    hr_comments = fields.Text(string='HR Comments', readonly=True)

    # Adding chatter fields
    message_follower_ids = fields.Many2many('mail.followers', 'employee_gate_pass_message_followers_rel',
                                            'gate_pass_id', 'follower_id', string='Followers')
    message_ids = fields.One2many('mail.message', 'res_id', domain=[('model', '=', 'employee.gate_pass')],
                                  string='Messages')

    def action_submit(self):
        self.gate_pass_number = self.env['ir.sequence'].next_by_code('employee.gate')
        for record in self:
            if record.is_hod_in == 'no':
                # If HOD is not in, directly set the status to 'pending_hr_approval'
                record.write({'status': 'pending_hr_approval'})
                template = self.env.ref('employee-gate-pass.employee_gate_pass_email')
                email_body = f"""
                   Dear HR,<br><br>
                   {record.employee_name.name}, gate pass request has been approved by the H.O.D.
                   Find details below: <br><br>
                   Purpose: {self.purpose}<br>
                   Reason: {self.reason_type}<br>
                   Time Out {self.time_leave + timedelta(minutes=180)}<br>
                   Click the link below for more details:<br>
                   <a href="https://odoo.neiltd.com/web#id={record.id}&amp;view_type=form&amp;model=employee.gate_pass">
                   Gate Pass Details</a><br>
                   Regards,<br>
                   {self.employee_name.name}
                """
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'hr@neiltd.com', 'subject': 'Gate Pass Submitted', 'body_html': email_body})
                template.send_mail(record.id, force_send=True)
                return {
                    'name': 'Employee Gate Pass',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'kanban,tree,form',
                    'res_model': 'employee.gate_pass'
                }
            else:
                # If HOD is in, set the status to 'pending_hod_approval'
                record.write({'status': 'pending_hod_approval'})
                template = self.env.ref('employee-gate-pass.employee_gate_pass_email')
                email_body = f"""
                   Dear {record.employee_name.parent_id.name},<br><br>
                   {record.employee_name.name}, is requesting  for a gate pass.Find details below: <br><br>
                   Purpose: {self.purpose}<br>
                   Reason: {self.reason_type}<br>
                   Time Out {self.time_leave + timedelta(minutes=180)}<br>
                   Click the link below for more details:<br>
                   <a href="https://odoo.neiltd.com/web#id={record.id}&amp;view_type=form&amp;model=employee.gate_pass">Gate Pass Details</a><br><br>
                   Regards,<br>
                   {self.employee_name.name}
                """
                template.write(
                    {'email_from': 'info@neiltd.com',
                     'email_to': self.employee_name.parent_id.work_email,
                     'subject': 'Gate Pass Submitted', 'body_html': email_body})
                template.send_mail(record.id, force_send=True)
                return {
                    'name': 'Employee Gate Pass',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'kanban,tree,form',
                    'res_model': 'employee.gate_pass'
                }

    def action_approve(self):
        if self.status == 'pending_hod_approval':
            return {
                'name': 'HOD Approval Wizard',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'gate_pass.approval',
                'view_id': self.env.ref('employee-gate-pass.wizad_approval_view').id,
                'target': 'new',
                'context': {
                    'gate_pass_id': self.id
                }
            }
        else:
            raise ValidationError('Something is wrong')

    def action_hr_approval(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'hr@neiltd.com':
            return {
                'name': 'HR Approval Wizard',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'gate_pass.approval',
                'view_id': self.env.ref('employee-gate-pass.hr_approval_wizard').id,
                'target': 'new',
                'context': {
                    'gate_pass_id': self.id
                }
            }
        else:
            raise ValidationError('Something is wrong')

    def approval_effect(self):
        if self.status == 'pending_hod_approval':
            self.write({'status': 'pending_hr_approval'})
            template = self.env.ref('employee-gate-pass.employee_gate_pass_email')
            email_body = f"""
                   Dear HR,<br><br>
                   {self.employee_name.name}, gate pass request has been approved by the H.O.D.
                   Find details below: <br><br>
                   Purpose: {self.purpose}<br>
                   Reason: {self.reason_type}<br>
                   Time Out {self.time_leave + timedelta(minutes=180)}<br>
                   H.O.D Comments: {self.hod_comments}<br>
                   Click the link below for more details:<br>
                   <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=employee.gate_pass">
                   Gate Pass Details</a><br>
                   Regards,<br>
                   {self.employee_name.name}
              """
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'hr@neiltd.com', 'subject': 'Gate Pass Approval Request', 'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        elif self.status == 'pending_hr_approval':
            # Notification To the Employee
            if 'employee.notifications' in self.env:
                self.env['employee.notifications'].create({
                    'employee_id': self.employee_name.id,
                    'state': 'active',
                    'notification': f'Dear {self.employee_name.name}, Please note that your gate pass '
                                    f'request has been fully approve. Security team has been notified on the '
                                    f'same.',
                    'end': datetime.now() + timedelta(days=1),
                })
            if self.coming_back == 'no':
                self.write({'status': 'approved'})
                # Email To security
                template = self.env.ref('employee-gate-pass.employee_gate_pass_email')
                email_body = f"""
                                  To NEI Security,<br>
                                  Gate pass has been issued to {self.employee_name.name}. He/She is expected to leave at 
                                   {self.time_leave + timedelta(minutes=180)} and will not be returning to work today.
                                   <br>
                                   HR Comments: <br>
                                   {self.hr_comments}
                                  Regards,<br>
                                  HR
                              """
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'sec_neiltd@outlook.com', 'subject': 'GATE PASS APPROVED',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
            else:
                self.write({'status': 'pending_return'})
                # Send email to employee if gate pass is approved
                template = self.env.ref('employee-gate-pass.employee_gate_pass_email')
                email_body = f"""
                                To NEI Security,<br>
                                Gate pass has been issued to {self.employee_name.name}. He/She is expected to leave at 
                                {self.time_leave + timedelta(minutes=180)} and will be returning to work today.
                                <br>
                                HR Comments: <br>
                                {self.hr_comments}
                                <br>Regards,<br>
                                HR
                                             """
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'sec_neiltd@outlook.com', 'subject': 'GATE PASS APPROVED',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)

    def action_reject(self):
        self.write({'status': 'rejected'})
        if 'employee.notifications' in self.env:
            self.env['employee.notifications'].create({
                'employee_id': self.employee_name.id,
                'state': 'active',
                'notification': f'Dear {self.employee_name.name}, Please note that your gate pass '
                                f'request has been rejected.',
                'end': datetime.now() + timedelta(days=1),
            })

    def action_confirm_return(self):
        return {
            'name': 'Security Confirmation',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'gate_pass.approval',
            'view_id': self.env.ref('employee-gate-pass.wizard_security_confirmation').id,
            'target': 'new',
            'context': {
                'gate_pass_id': self.id
            }
        }

    def return_email(self):
        template = self.env.ref('employee-gate-pass.employee_gate_pass_email')
        email_body = f"""
                                        Dear HR,<br>
                                        Kindly note that {self.employee_name.name}, has returned to work at  
                                        {self.time_returned + timedelta(minutes=180)}.
                                        <br>Regards,<br>
                                        HR
                                                     """
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'hr@neiltd.com, admin@neiltd.com', 'subject': 'Employee Gate Pass Returned',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def hod_notification_email(self):
        template = self.env.ref('employee-gate-pass.employee_gate_pass_email')
        email_body = f"""
                                        Dear {self.hod},<br>
                                        Kindly note that {self.employee_name.name}, has raised a gate pass request.
                                        The request has been approved by the HR. He/she will be leaving at 
                                        {self.time_leave + timedelta(minutes=180)}.
                                        <br>Regards,<br>
                                        HR
                                                     """
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.head_of_dep.work_email, 'subject': 'Employee Gate Pass Requested',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
