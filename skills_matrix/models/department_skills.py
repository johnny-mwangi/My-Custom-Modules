from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError
AVAILABLE_PRIORITIES = [
    ('0', 0),
    ('1', 1),
    ('2', 2),
    ('3', 3),
    ('4', 4),
]


class SkillsMatrix(models.Model):
    _name = "skills.matrix"
    _description = 'Required Skills To The Department'

    name = fields.Char('Skills')
    score = fields.Char(string='Minimum Score')
    skills_department = fields.Many2one('hr.department', string='Skills', readonly=False)
    skills_position = fields.Many2one('hr.job', string='Position Skills', readonly=False)


class EmployeeSkillsMatrix(models.Model):
    _name = "employee.skills.matrix"
    _description = 'Employee Skills'

    skills_employee = fields.Many2one('hr.employee', string='Employee Skills', readonly=True)
    # skill_type = fields.Char(string='Skill Name')
    skill_type_department = fields.Many2one('skills.matrix', string='Skill Name', required=True,
                                            domain="[('skills_position.name', '=', parent.job_title)]")

    employee_score = fields.Selection(AVAILABLE_PRIORITIES, string='Employee Score', default='0')
    skill_score = fields.Integer(string='Score', compute='employee_rate', readonly=True)
    computed_color = fields.Char(compute='_compute_color', store=True)

    def submit_report(self):
        record = self.env['hr.employee'].search([('name', '=', self.skills_employee.name)])
        record.employee_score = self.employee_score
        self.env.cr.commit()
        return {'type': 'ir.actions.act_window_close'}

    def name_get(self):
        result = []
        for record in self:
            skill_name = record.skill_type_department.name
            result.append((record.id, skill_name))
        return result

    def employee_rate(self):
        for record in self:
            if record.employee_score == '1':
                record.skill_score = 25
            elif record.employee_score == '2':
                record.skill_score = 50
            elif record.employee_score == '3':
                record.skill_score = 75
            elif record.employee_score == '4':
                record.skill_score = 100
            else:
                record.skill_score = 0

    @api.depends('skill_score')
    def _compute_color(self):
        for record in self:
            if record.skill_score <= 50:
                record.computed_color = 'red'
            elif 50 < record.skill_score < 75:
                record.computed_color = 'blue'
            else:
                record.computed_color = 'green'


class RelateEmployeeSkills(models.Model):
    _inherit = 'hr.employee'
    display_skills = fields.One2many('employee.skills.matrix', 'skills_employee', string='Employee Skills', store=True)
    employee_score = fields.Selection(AVAILABLE_PRIORITIES, string='Employee Score', default='0', tracking=True)

    # This should be a cron function
    def employee_to_train(self):
        print('Hollow World')
        trainee = self.env['employee.skills.matrix'].search(['|', '|', ('employee_score', '=', '1'),
                                                             ('employee_score', '=', '2'),
                                                             ('employee_score', '=', '0')])
        print('Going on')

        for training_attendant in trainee:
            doc_values = {
                'employee_name': training_attendant.skills_employee.name,
                'department': training_attendant.skills_employee.department_id.name,
                'skill_name': training_attendant.skill_type_department.name,
                'skill_score': training_attendant.employee_score,
            }
            training_class = self.env['skills.training'].create(doc_values)
            print('Created')


class RelateSkillsDepartment(models.Model):
    _inherit = 'hr.department'
    department_skills = fields.One2many('skills.matrix', 'skills_department', string='Skills', tracking=True)


class PositionSkills(models.Model):
    _inherit = 'hr.job'
    position_skills = fields.One2many('skills.matrix', 'skills_position', string='Skills', tracking=True)


class TrainingSkills(models.Model):
    _name = "skills.training"
    _description = 'Skills Training Needed'

    employee_name = fields.Char(string='Employee')
    department = fields.Char(string='Department')
    skill_name = fields.Char(string='Skill Name')
    skill_score = fields.Char(string='Skill Score')
    state = fields.Selection([('pending', 'Pending'), ('done', 'Done')], default='pending', string='Training State')
