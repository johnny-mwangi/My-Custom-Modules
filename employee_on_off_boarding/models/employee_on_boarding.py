from odoo import models, fields
score_point = [
    ('0', 0),
    ('1', 1),
    ('2', 2),
    ('3', 3),
    ('4', 5),
    ('5', 5)
]

# from datetime import datetime, date, timedelta


class EmployeeOnboarding(models.Model):
    _name = "employee.on_boarding"
    _description = "Employee Onboarding Model"
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = "id desc"
    _rec_name = 'employee_id'

    employee_id = fields.Many2one('hr.employee', string='Name')
    state = fields.Selection([('new', 'New'), ('done', 'Done')], string='Status', default='new')
    on_boarding_date = fields.Date(string='Date')
    id_number = fields.Char(string='ID.No')
    job_title = fields.Char(string='Job Title')
    department = fields.Many2one('hr.department', string='Department')
    department_name = fields.Char(string='Department Name', related='department.name')
    designation = fields.Many2one('hr.job', string='Designation')
    join_date = fields.Date(string='Date Of Joining')
    attendance = fields.Char(string='Remarks')
    health_safety = fields.Char(string='Remarks')
    phone_use = fields.Char(string='Remarks')
    leave_policy = fields.Char(string='Remarks')
    environment = fields.Char(string='Remarks')
    rules = fields.Char(string='Remarks')
    agreement = fields.Char(string='Remarks')
    # Rating the on boarding
    overall = fields.Selection(score_point, "Overall", default='0')
    organized = fields.Selection(score_point, "Organized?", default='0')
    of_help = fields.Selection(score_point, "Of Help?", default='0')
    informative = fields.Selection(score_point, "Informative?", default='0')

    what_best_part = fields.Text(string='What was the best part of the orientation')
    add = fields.Text(string='Anything to add?')
    add_topic = fields.Text(string='Any topic to add?')
    get_to = fields.Text(string='How did you find out?')

    # department walk through
    # HR
    hr = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'HR')])
    hr_activity = fields.Text(string='Activity')
    hr_signature = fields.Binary(string='Signature')
    # Sales
    sales = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'SALES')])
    sales_activity = fields.Text(string='Activity')
    sales_signature = fields.Binary(string='Signature')
    # Accounts
    accounts = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'FINANCE')])
    accounts_activity = fields.Text(string='Activity')
    accounts_signature = fields.Binary(string='Signature')
    # Procurement
    procurement = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'PROCUREMENT')])
    procurement_activity = fields.Text(string='Activity')
    procurement_signature = fields.Binary(string='Signature')
    # DND
    dnd = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'D&D')])
    dnd_activity = fields.Text(string='Activity')
    dnd_signature = fields.Binary(string='Signature')
    # QC
    qc = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'QHSE')])
    qc_activity = fields.Text(string='Activity')
    qc_signature = fields.Binary(string='Signature')
    # Marketing
    marketing = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'MARKETING')])
    marketing_activity = fields.Text(string='Activity')
    marketing_signature = fields.Binary(string='Signature')
    # NPSL
    nps = fields.Many2one('hr.employee', domain=[('company_id.name', 'ilike', 'SYSTEMS')])
    npsl_activity = fields.Text(string='Activity')
    npsl_signature = fields.Binary(string='Signature')
    # Warehouse
    warehouse = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'WAREHOUSING')])
    warehouse_activity = fields.Text(string='Activity')
    warehouse_signature = fields.Binary(string='Signature')
    # NPSL_prod
    npsl_prod = fields.Many2one('hr.employee', domain=[('company_id.name', 'ilike', 'SYSTEMS')])
    npsl_prod_activity = fields.Text(string='Activity')
    npsl_prod_signature = fields.Binary(string='Signature')
    # Solar
    solar = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'SOLAR')])
    solar_activity = fields.Text(string='Activity')
    solar_signature = fields.Binary(string='Signature')
    # Production
    production = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'PRODUCTION')])
    production_activity = fields.Text(string='Activity')
    production_signature = fields.Binary(string='Signature')
    # Powder production
    powder_production = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'POWDER')])
    powder_production_activity = fields.Text(string='Activity')
    powder_production_signature = fields.Binary(string='Signature')
    # Powder coating
    powder_coating = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'POWDER')])
    powder_coating_activity = fields.Text(string='Activity')
    powder_coating_signature = fields.Binary(string='Signature')
    # Maintenance
    maintenance = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'MAINTENANCE')])
    maintenance_activity = fields.Text(string='Activity')
    maintenance_signature = fields.Binary(string='Signature')
    # IT
    it = fields.Many2one('hr.employee', domain=[('department_id.name', 'ilike', 'IT')])
    it_activity = fields.Text(string='Activity')
    it_signature = fields.Binary(string='Signature')

    # Declaration
    employee_signature = fields.Binary(string='Employee Signature')
    hod_signature = fields.Binary(string='HOD Signature')
    hr_decree_signature = fields.Binary(string='HR Signature')
    declaration_date = fields.Date(string='Declaration Date')
    hod_date = fields.Date(string='Declaration Date')
    hr_date = fields.Date(string='Declaration Date')

    def complete_on_boarding(self):
        self.state = 'done'
        self.employee_id.onboarding = 'onboaded'
        return {
            'name': 'Employees',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'hr.employee',
            'res_id': self.employee_id.id,
        }


