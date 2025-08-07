from odoo.exceptions import ValidationError,UserError
from datetime import datetime, timedelta
from odoo.tools.translate import _
from odoo import api, fields, models, http


class RequestLeave(models.Model):
    _inherit = ['hr.leave']

    hod = fields.Char('HOD', readonly=True, related='employee_id.parent_id.name')
    leave_kind = fields.Selection([('annual', 'Annual Leave'),
                                   ('sick', 'Sick Leave'),
                                   ('maternity', 'Maternity Leave'),
                                   ('paternity', 'Paternity Leave'),
                                   ('unpaid', 'Unpaid Leave'),
                                   ('adoptive', 'Adoptive Leave')], string='Leave Type',
                                  required=True, default='annual')
    state = fields.Selection([
        ('draft', 'New'),
        ('confirm', 'Pending HOD Approval'),
        ('refuse', 'Declined'),
        ('validate1', 'Pending HR Approval'),
        ('validate', 'Approved')
    ], string='Status', default='draft', store=True, tracking=True, copy=False, readonly=False,
        help="The status is set to 'To Submit', when a time off request is created." +
             "\nThe status is 'To Approve', when time off request is confirmed by user." +
             "\nThe status is 'Refused', when time off request is refused by manager." +
             "\nThe status is 'Approved', when time off request is approved by manager.")
    hod_comments = fields.Text('HOD Approval Comments', readonly=True)
    hr_comments = fields.Text('HR Approval Comments', readonly=True)
    number_of_days = fields.Float(
        'Duration (Days)', store=True, readonly=True, copy=False, tracking=True,
        help='Number of days of the time off request. Used in the calculation. To manually correct the duration, use this field.')
    holiday_type = fields.Selection([
        ('employee', 'By Employee'),
        ('company', 'By Company'),
        ('department', 'By Department'),
        ('category', 'By Employee Tag')],
        string='Allocation Mode', readonly=True, required=True, default='employee',
        help='By Employee: Allocation/Request for individual Employee, By Employee Tag: Allocation/Request for group of employees in category')
    # employee_id = fields.Many2one(
    #     'hr.employee', compute='_compute_from_holiday_type', store=True, string='Employee', index=True, readonly=False,
    # #     ondelete="restrict",
    #     states={'cancel': [('readonly', True)], 'refuse': [('readonly', True)], 'validate1': [('readonly', True)],
    #             'validate': [('readonly', True)]},
    #     tracking=True)
    serial_number = fields.Char(string='Leave No', readonly=True, copy=False)
    leave_balance_value = fields.Float(string='Leave Balance', store=True)
    employee_taking_over = fields.Many2one('hr.employee', string='Employee Taking Over', required=True)
    field_state = fields.Selection([('unlock', 'Unlock'), ('lock', 'Lock')], default='unlock')
    leave_attachment = fields.Binary(string='Supportive Document')

    # @api.model
    # def _sequence(self, vals):
    #     vals['serial_number'] = self.env['ir.sequence'].next_by_code('leave.main') or '/'
    #     return super(RequestLeave, self).create(vals)


    @api.constrains('date_from', 'date_to', 'employee_id')
    def _check_date_state(self):
        if self.env.context.get('leave_skip_state_check'):
            return
        for holiday in self:
            if holiday.state in ['cancel', 'refuse', 'validate']:
                raise ValidationError(_("This modification is not allowed in the current state."))

    @api.onchange('employee_id')
    def employee_check(self):
        item_id = self.env.context.get('user_name')
        item = self.env['hr.employee'].search([('name', '=', item_id)])
        if self.employee_id.name != item.name:
            self.employee_id = item.id

    @api.depends('employee_id', 'employee_ids')
    def _compute_from_employee_id(self):
        for holiday in self:
            holiday.manager_id = holiday.employee_id.parent_id.id
            if holiday.holiday_status_id.requires_allocation == 'no':
                continue
            if not holiday.employee_id or len(holiday.employee_ids) > 1:
                holiday.holiday_status_id = False
            elif holiday.employee_id.user_id != self.env.user and holiday._origin.employee_id != holiday.employee_id:
                if holiday.employee_id and not holiday.holiday_status_id.with_context(
                        employee_id=holiday.employee_id.id).has_valid_allocation:
                    holiday.holiday_status_id = False
            holiday.holiday_status_id = False

    @api.onchange('holiday_type')
    def holiday_type_change(self):
        if self.holiday_type == 'employee':
            pass
        else:
            if self.env.user.login == 'hr@neiltd.com' or self.env.user.login == 'info@neiltd.com':
                pass
            else:
                self.holiday_type = 'employee'

    def check_leave_balance(self):
        item_id = self.env.context.get('user_name')
        item = self.env['hr.employee'].search([('name', '=', item_id)])
        self.ensure_one()
        return {
                   'name': 'Leave Request',
                   'type': 'ir.actions.act_window',
                   'view_mode': 'tree,form',
                   'res_model': 'hr.leave',
                   'domain': [('employee_id', '=', item.id)],
        }

    @api.depends('holiday_type')
    def _compute_from_holiday_type(self):
        item_id = self.env.context.get('user_name')
        item = self.env['hr.employee'].search([('name', '=', item_id)])
        for holiday in self:
            if holiday.holiday_type == 'employee':
                if not holiday.employee_id:
                    holiday.employee_id = item.id
                holiday.mode_company_id = False
                holiday.category_id = False
            elif holiday.holiday_type == 'company':
                holiday.employee_id = False
                if not holiday.mode_company_id:
                    holiday.mode_company_id = self.env.company.id
                holiday.category_id = False
            elif holiday.holiday_type == 'department':
                holiday.employee_id = False
                holiday.mode_company_id = False
                holiday.category_id = False
            elif holiday.holiday_type == 'category':
                holiday.employee_id = False
                holiday.mode_company_id = False
            else:
                holiday.employee_id = self.env.context.get('default_employee_id') or self.env.user.employee_id

    def action_approve(self):
        item_id = self.env.context.get('user_name')
        if self.employee_id.parent_id.name == item_id:
            return {
                'name': 'HOD Approval',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'leave.approvals',
                'target': 'new',
                'view_id': self.env.ref('leave_request.leave_approval_form').id,
                'context': {
                    'leave_id': self.id,
                },
            }
        else:
            raise ValidationError('You can not approve this Request')

    def hod_approval(self):
        # if validation_type == 'both': this method is the first approval approval
        # if validation_type != 'both': this method calls action_validate() below
        if any(holiday.state != 'confirm' for holiday in self):
            raise UserError(_('Time off request must be confirmed ("To Approve") in order to approve it.'))

        current_employee = self.env.user.employee_id
        self.filtered(lambda hol: hol.validation_type == 'both').write(
            {'state': 'validate1', 'first_approver_id': current_employee.id})
        self.email_to_hr()

        # Post a second message, more verbose than the tracking message
        for holiday in self.filtered(lambda holiday: holiday.employee_id.user_id):
            holiday.message_post(
                body=_(
                    'Your %(leave_type)s planned on %(date)s has been accepted',
                    leave_type=holiday.holiday_status_id.display_name,
                    date=holiday.date_from
                ),
                partner_ids=holiday.employee_id.user_id.partner_id.ids)

        # self.filtered(lambda hol: not hol.validation_type == 'both').action_validate()
        # if not self.env.context.get('leave_fast_create'):
        #     self.activity_update()
        # return True

    def action_refuse(self):
        if self.holiday_type == 'employee':
            item_id = self.env.context.get('user_name')
            if self.employee_id.parent_id.name == item_id:
                current_employee = self.env.user.employee_id
                if any(holiday.state not in ['draft', 'confirm', 'validate', 'validate1'] for holiday in self):
                    raise UserError(_('Time off request must be confirmed or validated in order to refuse it.'))

                validated_holidays = self.filtered(lambda hol: hol.state == 'validate1')
                self.rejection_email()
                validated_holidays.write({'state': 'refuse', 'first_approver_id': current_employee.id})
                (self - validated_holidays).write({'state': 'refuse', 'second_approver_id': current_employee.id})
                # Delete the meeting
                self.mapped('meeting_id').write({'active': False})
                # If a category that created several holidays, cancel all related
                linked_requests = self.mapped('linked_request_ids')
                if linked_requests:
                    linked_requests.action_refuse()

                # Post a second message, more verbose than the tracking message
                for holiday in self:
                    if holiday.employee_id.user_id:
                        holiday.message_post(
                            body=_('Your %(leave_type)s planned on %(date)s has been refused', leave_type=holiday.holiday_status_id.display_name, date=holiday.date_from),
                            partner_ids=holiday.employee_id.user_id.partner_id.ids)

                self._remove_resource_leave()
                self.activity_update()
                return True
            else:
                raise ValidationError('You can not decline this Request')
        else:
            if self.env.user.login == 'hr@neiltd.com' or self.env.user.login == 'info@neiltd.com':
                self.state = 'refuse'
            else:
                raise ValidationError('You can not decline at this point')

    def my_approvals(self):
        item_id = self.env.context.get('user_name')
        self.ensure_one()
        return {
            'name': 'My Approvals',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'hr.leave',
            'domain': [('hod', '=', item_id)],

        }

    def action_validate_pro(self):
        return {
            'name': 'HR Approval',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'leave.approvals',
            'target': 'new',
            'view_id': self.env.ref('leave_request.leave_approval_form').id,
            'context': {
                'leave_id': self.id,
            },
        }

    #

    def action_confirm(self):
        self.serial_number = self.env['ir.sequence'].next_by_code('leave.main')
        if self.holiday_type == 'employee':
            # if self.filtered(lambda holiday: holiday.state != 'draft'):
            #     raise UserError(_('Time off request must be in Draft state ("To Submit") in order to confirm it.'))
            self.write({'state': 'confirm'})
            self.email_to_hod()
            holidays = self.filtered(lambda leave: leave.validation_type == 'no_validation')
            if holidays:
                holidays.sudo().action_validate()
            self.activity_update()
            return True
        else:
            self.write({'state': 'validate1'})

    def email_to_hod(self):
        template = self.env.ref('leave_request.leave_request_email_template')
        email_body = f'Dear {self.hod},<br>' \
                     f'Kindly note that a leave request of number {self.serial_number}, ' \
                     f'raised by {self.employee_id.name}.<br>' \
                     f'Has been sent to you for approval<br>' \
                     f'Login to Leave Request to approve or reject the request.<br>' \
                     f'Link to app <br>' \
                     f'https://odoo.neiltd.com' \
                     f'<br>Regards,' \
                     f'<br> {self.employee_id.name}'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.employee_id.parent_id.work_email,
                        'subject': f'Leave Request Approval',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'HOD Approval Request')

    def email_to_hr(self):
        template = self.env.ref('leave_request.leave_request_email_template')
        email_body = f'Dear HR,<br>' \
                     f'Kindly note, a leave request of number {self.serial_number} raised by {self.employee_id.name}, ' \
                     f'has been approved by HOD and now is pending your approval.<br>' \
                     f'Login to Leave Request to approve or reject the request.<br>' \
                     f'Link to app <br>' \
                     f'https://odoo.neiltd.com' \
                     f'<br>Regards,' \
                     f'<br> {self.hod}'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'hr@neiltd.com,admin@neiltd.com',
                        'subject': f'Leave Request Approval',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'HR Approval Request')

    def full_approval_email(self):
        template = self.env.ref('leave_request.leave_request_email_template')
        email_body = f'Dear {self.employee_id.name},<br>' \
                     f'Kindly note that your {self.holiday_status_id.display_name} request has been approved.<br>' \
                     f'You will be on leave as from {self.request_date_from} and report back ' \
                     f'on<br>' \
                     f'<b>{self.request_date_to + timedelta(days=1)}</b>' \
                     f'<br>Regards,' \
                     f'<br> Nationwide HR'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.employee_id.private_email,
                        'subject': f'Leave Request Approved',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Leave Request Approved')

    def take_over_email(self):
        template = self.env.ref('leave_request.leave_request_email_template')
        email_body = f'Dear {self.employee_taking_over.name},<br>' \
                     f'{self.holiday_status_id.display_name} for {self.employee_id.name} from {self.request_date_from} ' \
                     f'to {self.request_date_to} has been approved.<br>' \
                     f'As discussed, you will be taking over their duties for the period.' \
                     f'<br>Regards,' \
                     f'<br> Nationwide HR'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.employee_taking_over.private_email,
                        # 'email_to':  self.employee_id.work_email,
                        'subject': f'Duty Take Over',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Duty Take Over')

    def rejection_email(self):
        if self.state == 'confirm':
            template = self.env.ref('leave_request.leave_request_email_template')
            email_body = f'Dear {self.employee_id.name},<br>' \
                         f'Kindly note that your leave request nuber {self.serial_number}' \
                         f' has been declined by your HOD.<br>' \
                         f'Link to app <br>' \
                         f'https://odoo.neiltd.com' \
                         f'<br>Regards,' \
                         f'<br> {self.hod}'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': self.employee_id.private_email,
                            'subject': f'Leave Request Declined',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
            self.message_post(body=email_body, subject=f'Leave Request Declined')
        else:
            print('I Want Problems')

    def rejection_final_email(self):
        template = self.env.ref('leave_request.leave_request_email_template')
        email_body = f'Dear {self.employee_id.name},<br>' \
                     f'Kindly note that your leave request has been declined by HR.<br>' \
                     f'Link to app <br>' \
                     f'https://odoo.neiltd.com' \
                     f'<br>Regards,' \
                     f'<br> Nationwide HR'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to':  self.employee_id.work_email,
                        # 'email_to': self.employee_id.personal_email,
                        'subject': f'Leave Request Declined',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Leave Request Declined')

    def unlink(self):
        # Check for a condition that prevents deletion
        for record in self:
            if record.employee_id and self.env.user.login != 'info@neiltd.com':
                raise ValidationError("This action is not acceptable. What exactly is your goal??")
        return super(RequestLeave, self).unlink()

    @api.depends('holiday_status_id', 'employee_id', 'holiday_type', 'request_date_from', 'request_date_to')
    @api.onchange('holiday_status_id', 'employee_id', 'holiday_type', 'request_date_from', 'request_date_to')
    def this_is_draft(self):
        self.write({'state': 'draft'})

    @api.depends('employee_id', 'employee_ids')
    @api.onchange('employee_id', 'employee_ids')
    def set_employee_ids(self):
        self.write({'employee_ids': [(4, self.employee_id.id)]})

    @api.depends('holiday_status_id')
    @api.onchange('holiday_status_id')
    def look_for_balance(self):
        for leave in self:
            allocated_employees = self.env['hr.leave.allocation'].search([
                ('employee_id', '=', leave.employee_id.id),
                ('state', '=', 'validate')
            ])
            allocated_days_total = sum(allocation.number_of_days_display for allocation in allocated_employees)
            used_leaves = self.env['hr.leave'].search([
                ('holiday_status_id', '=', leave.holiday_status_id.id),
                ('employee_id', '=', leave.employee_id.id),
                ('state', 'not in', ['draft', 'refuse', 'confirm', 'validate1'])
            ])
            used_days_total = sum(used_leave.number_of_days_display for used_leave in used_leaves)
            leave.leave_balance_value = float(allocated_days_total) - float(used_days_total)


class LogInLeaveRequest(models.TransientModel):
    _name = "login.leave"
    _description = 'Log into leave request'
    _rec_name = 'employee_name'

    employee_name = fields.Many2one('hr.employee', string='Name')
    security_pin = fields.Char(string='ID/Passport Number')
    trust_pin = fields.Char(string='Pin', related='employee_name.identification_id', readonly=True)

    def login_button(self):
        if self.employee_name:
            if self.security_pin == self.trust_pin:
                self.ensure_one()
                return {
                    'name': 'Leave Request',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'tree,form',
                    'res_model': 'hr.leave',
                    'domain': [('employee_id.name', '=', self.employee_name.name)],
                    'context': {
                        'user_name': self.employee_name.name,
                    },
                }
            else:
                raise ValidationError('ID Number does not match the username')
        else:
            raise ValidationError('Please fill in the Login details')

    def hod_login_button(self):
        if self.employee_name:
            if self.security_pin == self.trust_pin:
                return {
                    'name': 'Approve Leave Request',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'tree,form',
                    'res_model': 'hr.leave',
                    'domain': [('hod', '=', self.employee_name.name)],
                    'context': {
                        'user_name': self.employee_name.name,
                    },
                }
            else:
                raise ValidationError('ID Number does not match the username')
        else:
            raise ValidationError('Please fill in the Login details')

    def hr_login_button(self):
        return {
            'name': 'Approve Leave Request',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'hr.leave',
            'domain': [('state', '=', 'validate1')],
            'context': {
                'user_name': self.employee_name.name,
            },
        }
