from odoo import models, fields


class EmployeeClearanceForm(models.Model):
    _name = "exit.form"
    _description = "Employee Exit Form Model"
    _order = "id desc"
    _rec_name = 'employee_id'

    employee_id = fields.Many2one('hr.employee', string='Employee Name')
    id_number = fields.Char(string='Employee Number')
    designation = fields.Many2one('hr.job', string='Designation')
    off_boarding_type = fields.Selection([('resignation', 'Resignation'), ('termination', 'Termination')],
                                         string='Exit Type')
    clearance_ids = fields.One2many('clearance.log', 'log_ids', string='Clear')
    state = fields.Selection([('new', 'New'), ('done', 'Done')], string='Status', default='new')

    # Table fields-e\

    def complete_off_boarding(self):
        self.state = 'done'
        self.employee_id.onboarding = 'offboarding'
        return {
            'name': 'Employees',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'hr.employee',
            'res_id': self.employee_id.id,
        }


class ClearLogModel(models.Model):
    _name = 'clearance.log'
    _description = 'Clear In This Department'

    department = fields.Many2one('hr.department', string='Department')
    details = fields.Text(string='Details')
    department_representative = fields.Many2one('hr.employee', string='Name',
                                                domain="[('department_id', '=', department)]")
    date_signed = fields.Date(string='Date')
    signature_field = fields.Binary(string='Signature')
    log_ids = fields.Many2one('exit.form', string='Parent Model')


class DepartmentClearance(models.Model):
    _name = 'department.clearance'
    _description = 'Department Clearance Details'

    department = fields.Many2one('hr.department', string='Department')
    details = fields.Text(string='Details')


class StartOffboardingTransientModel(models.TransientModel):
    _name = 'start.off_boarding'
    _description = 'Transient model To Start Off boarding'

    off_boarding_type = fields.Selection([('resignation', 'Resignation'), ('termination', 'Termination')],
                                         string='Exit Type', required=True)
    dep_to_clear = fields.Many2many('hr.department', string='Clearance Departments', required=True)

    def action_start_off_boarding(self):
        item_id = self.env.context.get('employee_ids')
        employee = self.env['hr.employee'].browse(item_id)
        off_board = self.env['exit.form'].create({
            'employee_id': employee.id,
            # 'id_number': employee.identification_id,
            'designation': employee.job_id.id,
            'off_boarding_type': self.off_boarding_type,
        })
        for each in self.dep_to_clear:
            departmental_details = self.env['department.clearance'].search([('department', '=', each.id)])
            self.env['clearance.log'].create({
                'department': each.id,
                'details': departmental_details.details,
                'log_ids': off_board.id,
            })
        return {
            'name': 'EMPLOYEE EXIT CLEARANCE FORM',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'exit.form',
            'res_id': off_board.id,
        }
