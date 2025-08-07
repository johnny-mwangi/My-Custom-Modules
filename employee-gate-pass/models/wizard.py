from odoo import models, fields, api
from odoo.exceptions import ValidationError


class ApprovalWizard(models.TransientModel):
    _name = 'gate_pass.approval'
    _description = 'This will be gate pass approval wizard'

    hod_name = fields.Many2one('hr.employee', string='Name', readonly=False)
    id_number_test = fields.Char(string='User ID', related='hod_name.identification_id')
    id_name = fields.Char(string='ID Number')
    comment = fields.Text(string='Comment')
    token = fields.Integer(string='Token', required=False)

    # @api.model
    # def default_get(self, fields):
    #     box = super(ApprovalWizard, self).default_get(fields)
    #     if 'gate_pass_id' in self.env.context:
    #         main_id = self.env.context['gate_pass_id']
    #         main_record = self.env['employee.gate_pass'].browse(main_id)
    #         box['name'] = main_record.employee_name.parent_id.id
    #     return box

    def action_confirm(self):
        item_id = self.env.context.get('gate_pass_id')
        item = self.env['employee.gate_pass'].browse(item_id)
        if item.head_of_dep.identification_id == self.id_name:
            item.write({'hod_comments': self.comment})
            item.approval_effect()
            return {
                'name': 'Employee Gate Pass',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'employee.gate_pass'
            }
        else:
            raise ValidationError('Invalid ID NUmber')

    def hr_approval(self):
        item_id = self.env.context.get('gate_pass_id')
        item = self.env['employee.gate_pass'].browse(item_id)
        item.write({'hr_comments': self.comment})
        item.approval_effect()
        item.hod_notification_email()
        return {
            'name': 'Employee Gate Pass',
            'type': 'ir.actions.act_window',
            'view_mode': 'kanban,tree,form',
            'res_model': 'employee.gate_pass'
        }

    def action_reject(self):
        item_id = self.env.context.get('gate_pass_id')
        item = self.env['employee.gate_pass'].browse(item_id)
        if item.status == 'pending_hod_approval' and item.head_of_dep.identification_id == self.id_name:
            item.write({'hod_comments': self.comment})
            item.action_reject()
            return {
                'name': 'Employee Gate Pass',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'employee.gate_pass'
            }
        elif item.status == 'pending_hr_approval' and self.env.user.login == 'hr@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            item.write({'hr_comments': self.comment})
            item.action_reject()
            return {
                'name': 'Employee Gate Pass',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'employee.gate_pass'
            }
        else:
            raise ValidationError('Action not authorized')

    def action_confirm_return(self):
        if self.token == 73287489:
            item_id = self.env.context.get('gate_pass_id')
            item = self.env['employee.gate_pass'].browse(item_id)
            item.write({'status': 'approved'})
            item.write({'time_returned': fields.Datetime.now()})
            item.return_email()
            return {
                'name': 'Employee Gate Pass',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'employee.gate_pass'
            }
        else:
            raise ValidationError('Invalid token number')

