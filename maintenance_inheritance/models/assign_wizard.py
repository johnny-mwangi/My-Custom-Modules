from odoo import api, fields, models, http
from odoo.exceptions import ValidationError


class DelayReason(models.TransientModel):
    _name = "delay.reason"
    _description = 'Delay Reason'
    delay_reason = fields.Text(string='Delay Reason')

    def action_submit_reason(self):
        if self.delay_reason:
            item_id = self.env.context.get('maintenance_id')
            item = self.env['maintenance.request'].browse(item_id)
            state = self.env['maintenance.stage'].search([('name', '=', 'Pending HOD Approval')])
            item.stage_id = state.id
            item.status = 'hod'
            item.delay_reason = self.delay_reason
        else:
            raise ValidationError('Please state the delay reason')


class MyTransientHere(models.TransientModel):
    _name = "maintenance.assign"
    _description = 'Assigning A Corrective Action Request'

    assigned_by = fields.Many2one('hr.employee', string='Your Name')
    team = fields.Many2one('hr.employee', string='Your Name',
                           domain="[('department_id.name', '=', 'MAINTENANCE RESEARCH & DEVELOPMENT')]")
    security_pin = fields.Char(string='ID/Passport Number')
    trust_pin = fields.Char(string='security', related='assigned_by.identification_id')
    trust_pin2 = fields.Char(string='security', related='team.identification_id')
    assigned_to = fields.Many2many('hr.employee', string='Technicians',
                                   domain="[('department_id.name', '=', 'MAINTENANCE RESEARCH & DEVELOPMENT')]")
    deadline = fields.Datetime(string='Set Deadline')
    root_cause = fields.Text(string='Root Cause Analysis')
    action_taken = fields.Text(string='Immediate Action Taken')
    corrective_action = fields.Text(string='Corrective Action')
    work_log = fields.Text(string='Work Log')
    technician_rem = fields.Text(string='Additional Technician Remarks')
    spares_used = fields.Many2many('spare.store', string="Spares Used")
    user_comments = fields.Text(string='Comments')
    delay_reason = fields.Text(string='Delay Reason')

    @api.model
    def default_get(self, fields):
        defaults = super(MyTransientHere, self).default_get(fields)
        if 'maintenance_id_hod' in self.env.context:
            main_id = self.env.context['maintenance_id_hod']
            department = self.env['hr.department'].search([('name', '=', 'MAINTENANCE RESEARCH & DEVELOPMENT')])
            if department:
                defaults['assigned_by'] = department.manager_id.id
        return defaults

    # @api.model
    # def create(self, vals):
    #     record = super(MyTransientHere, self).create(vals)
    #     # Check if the 'maintenance_id_hod' is provided in the context
    #     item_id = vals.get('maintenance_id_hod') or self.env.context.get('maintenance_id_hod')
    #     if item_id:
    #         department = self.env['hr.department'].search([('name', '=', 'MAINTENANCE RESEARCH & DEVELOPMENT')])
    #         if department:
    #             # Assign manager_id to assigned_by field
    #             record.assigned_by = department.manager_id.id
    #     return record

    # Assign Task
    def action_assign(self):
        department = self.env['hr.department'].search([('name', '=', 'MAINTENANCE RESEARCH & DEVELOPMENT')])
        if self.security_pin == self.trust_pin and self.assigned_by.name == department.manager_id.name or self.env.user.login == 'info@neiltd.com':
            item_id = self.env.context.get('maintenance_id_hod')
            item = self.env['maintenance.request'].browse(item_id)
            item.assigned_to = self.assigned_to
            item.maintenance_d = self.deadline
            item.deadline = self.deadline
            item.start = 'waiting'
            item.schedule_date = self.deadline
            state = self.env['maintenance.stage'].search([('name', '=', 'Root Cause Analysis')])
            item.stage_id = state.id
            item.status = 'analysis'
            item.assign_email()
        else:
            raise ValidationError('Only HOD can assign a request task, check your details')

    # Mark Task As Done
    def mark_as_done(self):
        item_id = self.env.context.get('maintenance_id')
        item = self.env['maintenance.request'].browse(item_id)
        assigned = item.assigned_to
        if any(parameter.name == self.assigned_by.name for parameter in assigned) and self.security_pin == self.trust_pin or self.env.user.login == 'info@neiltd.com':
            # item.root_cause = self.root_cause
            item.action_taken = self.action_taken
            item.corrective_action = self.corrective_action
            item.work_log = self.work_log
            item.technician_rem = self.technician_rem
            state = self.env['maintenance.stage'].search([('name', '=', 'Pending User Approval')])
            item.stage_id = state.id
            item.status = 'user'
            item.am_done_email()
        else:
            raise ValidationError('You Are Not In The Team That Was Assigned This Task')

    def action_approve(self):

        item_id = self.env.context.get('maintenance_id')
        item = self.env['maintenance.request'].browse(item_id)
        if self.assigned_by.name == item.employee_id.name and self.security_pin == self.trust_pin or self.env.user.login == 'info@neiltd.com':
            item.user_comments = self.user_comments
            state = self.env['maintenance.stage'].search([('name', '=', 'Closed')])
            item.stage_id = state.id
            item.status = 'closed'
        else:
            raise ValidationError('Check your details. Are you sure you are the one who raised this request?')

    def action_decline(self):
        item_id = self.env.context.get('maintenance_id')
        item = self.env['maintenance.request'].browse(item_id)
        if self.assigned_by.name == item.employee_id.name and self.security_pin == self.trust_pin or self.env.user.login == 'info@neiltd.com':
            item.user_comments = self.user_comments
            state = self.env['maintenance.stage'].search([('name', '=', 'Root Cause Analysis')])
            item.stage_id = state.id
            item.state = 'analysis'
            item.use_decline()
        else:
            raise ValidationError('Check your details. Are you sure you are the one who raised this request?')

    # ---------------------------------------------------------------------------------------------------
    # Preventive maintenance Codes
    # ___________________________________________________________________________________________________
    # Preventive maintenance Delay Reason Code
    def action_submit_reason(self):
        if self.delay_reason:
            item_id = self.env.context.get('maintenance_id')
            item = self.env['maintenance.request'].browse(item_id)
            if any(parameter.name == self.assigned_by.name for parameter in
                   item.assigned_to) and self.security_pin == self.trust_pin or self.env.user.login == 'info@neiltd.com':
                state = self.env['maintenance.stage'].search([('name', '=', 'Pending HOD Approval')])
                item.stage_id = state.id
                item.status = 'hod'
                item.delay_reason = self.delay_reason
                item.update_maintenance_date()
            else:
                raise ValidationError('You Are Not In The Team That Was Assigned This Task')
        else:
            raise ValidationError('Please state the reason for delay')

    def action_am_done(self):
        item_id = self.env.context.get('maintenance_id')
        item = self.env['maintenance.request'].browse(item_id)
        if any(parameter.name == self.assigned_by.name for parameter in
               item.assigned_to) and self.security_pin == self.trust_pin or self.env.user.login == 'info@neiltd.com':
            state = self.env['maintenance.stage'].search([('name', '=', 'Pending HOD Approval')])
            item.stage_id = state.id
            item.status = 'hod'
            item.update_maintenance_date()
        else:
            raise ValidationError('You are not in the list of technicians working on this maintenance')

    def action_hod_approve(self):
        department = self.env['hr.department'].search([('name', '=', 'MAINTENANCE RESEARCH & DEVELOPMENT')])
        if self.security_pin == self.trust_pin and self.assigned_by.name == department.manager_id.name or self.env.user.login == 'info@neiltd.com':
            item_id = self.env.context.get('maintenance_id_hod')
            item = self.env['maintenance.request'].browse(item_id)
            if item:
                state = self.env['maintenance.stage'].search([('name', '=', 'Closed')])
                return item.write(
                    {'stage_id': state.id, 'status': 'closed',
                     'hod_comments': self.user_comments})
        else:
            raise ValidationError('Only HOD can Approve Maintenance')

    def action_decline_maintenance(self):
        department = self.env['hr.department'].search([('name', '=', 'MAINTENANCE RESEARCH & DEVELOPMENT')])
        if self.security_pin == self.trust_pin and self.assigned_by.name == department.manager_id.name or self.env.user.login == 'info@neiltd.com':
            item_id = self.env.context.get('maintenance_id_hod')
            item = self.env['maintenance.request'].browse(item_id)
            if item:
                state = self.env['maintenance.stage'].search([('name', '=', 'Task In Progress')])
                return item.write(
                    {'stage_id': state.id, 'status': 'progress',
                     'hod_comments': self.user_comments})
        else:
            raise ValidationError('Only HOD can Approve Maintenance')

    # --------------------------Consumable functions ------------------

    def action_request_consumables(self):
        item_id = self.env.context.get('maintenance_id')
        item = self.env['maintenance.request'].browse(item_id)
        if self.security_pin == self.trust_pin2 or self.env.user.login == 'info@neiltd.com':
            item.requestor = self.team.name
            item.action_start_task_pro()
        else:
            raise ValidationError('Check your details please.')

    def action_skip_requisition(self):
        item_id = self.env.context.get('maintenance_id')
        item = self.env['maintenance.request'].browse(item_id)
        if self.security_pin == self.trust_pin2 or self.env.user.login == 'info@neiltd.com':
            item.requestor = self.team.name
            item.action_skip_requisition_pro()
        else:
            raise ValidationError('Check your details please.')
