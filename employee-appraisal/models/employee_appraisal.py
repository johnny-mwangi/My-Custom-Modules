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
    ('5', 5)
]


class AppraisalMain(models.Model):
    _name = "appraisal"
    _description = 'Main Appraisal Model'
    _rec_name = 'employee_name'

    employee_name = fields.Many2one('hr.employee', string='Employee Name', required=True)
    department = fields.Many2one('hr.department', string='Department', related='employee_name.department_id')
    appraisal_date = fields.Date(string='Appraisal Date', readonly=True, default=lambda self: fields.Date.today())
    supervisor = fields.Many2one('hr.employee', string='Supervisor', related='employee_name.parent_id')
    is_supervisor = fields.Selection([('no', 'No'), ('yes', 'Yes')], string='Is Supervisor', required=True)
    appraisal_frequency = fields.Integer(string='Appraisal Frequency')
    next_date = fields.Date(string='Next Appraisal Date', readonly=True, store=True)
    frequency_type = fields.Selection([('day', 'Days'), ('month', 'Months'), ('year', 'Years')])
    state = fields.Selection([('new', 'New'), ('done', 'Done')], default='new')

    @api.depends('employee_name')
    @api.onchange('employee_name')
    def is_employee_there(self):
        honey = self.env['appraisal'].search([('employee_name.name', '=', self.employee_name.name)])
        if honey:
            raise ValidationError('Employee already registered for Appraisal')
        else:
            pass

    @api.model
    def create(self, vals):
        vals['state'] = 'done'
        return super(AppraisalMain, self).create(vals)

    def write(self, vals):
        if 'state' not in vals and self.state == 'new':
            vals['state'] = 'done'
        return super(AppraisalMain, self).write(vals)

    def raise_appraisal(self):
        self.done_date()
        item_id = self.env.context.get('default_name')
        head = self.supervisor.name
        if head == item_id:
            opening = self.env['appraisal.history'].search([('employee_name', '=', self.employee_name.name),
                                                            ('state', '=', 'new')], limit=1)
            if opening:
                self.ensure_one()
                return {
                    'name': 'Raise An Appraisal',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'appraisal.history',
                    'res_id': opening.id,
                }
            else:
                for appraisal in self:
                    doc_vals = {
                        'employee_name': appraisal.employee_name.name,
                        'department': appraisal.department.display_name,
                        'supervisor': appraisal.supervisor.name,
                        'state': 'new',
                        'is_supervisor': appraisal.is_supervisor,
                        'employee_email': appraisal.employee_name.private_email
                    }
                    new_appraisal = self.env['appraisal.history'].create(doc_vals)
                    return {
                        'name': 'Raise An Appraisal',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'form',
                        'res_model': 'appraisal.history',
                        'res_id': new_appraisal.id,
                    }
        else:
            raise ValidationError('You can not raise appraisal for this employee')

    def appraisal_history(self):
        history = self.env['appraisal.history'].search([('employee_name', '=', self.employee_name.name)])
        if history:
            self.ensure_one()
            return {
                'name': 'Appraisal History',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'appraisal.history',
                'domain': [('employee_name', '=', self.employee_name.name)],
            }
        else:
            raise ValidationError('There is no appraisal history for this employee')

    @api.depends('appraisal_frequency', 'frequency_type')
    def done_date(self):
        if self.frequency_type == 'day':
            self.write({'next_date': (datetime.now() + timedelta(days=self.appraisal_frequency)).strftime('%Y-%m-%d')})
        elif self.frequency_type == 'month':
            self.write(
                {'next_date': (datetime.now() + timedelta(days=self.appraisal_frequency * 30)).strftime('%Y-%m-%d')})
        elif self.frequency_type == 'year':
            self.write(
                {'next_date': (datetime.now() + timedelta(days=self.appraisal_frequency * 365)).strftime('%Y-%m-%d')})


# ---------------------------------------------------------------------------------------------------------------
class AppraisalHistory(models.Model):
    _name = "appraisal.history"
    _description = 'Appraisal History Model'
    _rec_name = 'employee_name'

    employee_name = fields.Char(string='Employee Name', readonly=True)
    employee_email = fields.Char('Employee Email')
    department = fields.Char(string='Department', readonly=True)
    supervisor = fields.Char(string='Supervisor', readonly=True)
    job_knowledge = fields.Selection(AVAILABLE_PRIORITIES, "Job Knowledge", default='0')
    job_skills = fields.Selection(AVAILABLE_PRIORITIES, "Quality Of Work", default='0')
    productivity = fields.Selection(AVAILABLE_PRIORITIES, "Productivity Of Employee", default='0')
    reliability = fields.Selection(AVAILABLE_PRIORITIES, "Reliability Of Employee", default='0')
    creativity = fields.Selection(AVAILABLE_PRIORITIES, "Initiative & Creativity", default='0')
    decision = fields.Selection(AVAILABLE_PRIORITIES, "Judgement", default='0')
    cooperation = fields.Selection(AVAILABLE_PRIORITIES, "Cooperation", default='0')
    planning = fields.Selection(AVAILABLE_PRIORITIES, "Planning & Organizing", default='0')
    directing = fields.Selection(AVAILABLE_PRIORITIES, "Directing & Controlling", default='0')
    decision_making = fields.Selection(AVAILABLE_PRIORITIES, "Decision Making", default='0')
    attendance = fields.Boolean(string='Consistent')
    remarks = fields.Text('Remarks')
    accomplishment = fields.Text('Noteworthy accomplishments')
    improvement = fields.Text('Actions taken to improve performance')
    goals = fields.Text('Professional Development Goals')
    employee_comments = fields.Text('Employee Comments')
    supervisor_comments = fields.Text('HOD/Supervisor Recommendation')
    is_supervisor = fields.Selection([('no', 'No'), ('yes', 'Yes')], string='Is Supervisor', readonly=True)
    appraisal_date = fields.Date(string='Appraisal Date', readonly=True, default=lambda self: fields.Date.today())

    average = fields.Float(string='Average Rating', compute='_compute_amount')
    average_int = fields.Integer(string='Average')
    state = fields.Selection([('new', 'New'), ('done', 'Done')])
    evaluation_from = fields.Selection(
        [('January', 'January'), ('February', 'February'), ('March', 'March'), ('April', 'April'), ('May', 'May'),
         ('June', 'June'), ('July', 'July'), ('August', 'August'), ('September', 'September'),
         ('October', 'October'), ('November', 'November'), ('December', 'December')], string='Evaluation From')
    evaluation_end = fields.Selection(
        [('January', 'January'), ('February', 'February'), ('March', 'March'), ('April', 'April'), ('May', 'May'),
         ('June', 'June'), ('July', 'July'), ('August', 'August'), ('September', 'September'),
         ('October', 'October'), ('November', 'November'), ('December', 'December')], string='Evaluation To')

    year = fields.Selection([(str(num), str(num)) for num in range(2023, (datetime.now().year) + 10)], 'Evaluation Year')

    @api.depends('job_knowledge', 'job_skills', 'productivity', 'reliability', 'creativity', 'decision',
                 'cooperation', 'planning', 'directing', 'decision_making')
    def _compute_amount(self):
        for record in self:
            job_knowledge_value = int(record.job_knowledge)
            job_skills_value = int(record.job_skills)
            productivity_value = int(record.productivity)
            reliability_value = int(record.reliability)
            creativity_value = int(record.creativity)
            decision_value = int(record.decision)
            cooperation_value = int(record.cooperation)
            planning_value = int(record.planning)
            directing_value = int(record.directing)
            decision_making_value = int(record.decision_making)
            if self.is_supervisor == 'no':
                total = job_knowledge_value + job_skills_value + productivity_value + reliability_value + \
                        creativity_value + decision_value + cooperation_value
                record.average = (total / 35) * 100
            else:
                total = job_knowledge_value + job_skills_value + productivity_value + reliability_value + \
                        creativity_value + decision_value + cooperation_value + planning_value + directing_value + \
                        decision_making_value
                record.average = (total / 50) * 100

    def submit_appraisal(self):
        self.write({'state': 'done'})
        self.average_int = self.average
        template = self.env.ref('employee-appraisal.mail_template')
        email_body = f'To HR,<br>' \
                     f'Kindly note that an employee appraisal for {self.employee_name}' \
                     f' has been submitted by {self.supervisor}.<br>' \
                     f'Supervisor comments: {self.supervisor_comments}.<br>' \
                     f'<br>Kind regards' \
                     f'<br> {self.supervisor}'
        template.write({'email_to': 'hr@neiltd.com',
                        'subject': f'Employee Appraisal Submitted',
                        'body_html': email_body})
        # Send the email
        template.send_mail(self.id, force_send=True)
        self.email_to_employee()

    def email_to_employee(self):
        template = self.env.ref('employee-appraisal.mail_template')
        email_body = f'Dear {self.employee_name},<br>' \
                     f'Following the performance appraisal interview held between yourself and your ' \
                     f'supervisor on {self.appraisal_date}<br>' \
                     f' The following are the HOD recommendations and average performance rating for the period.<br>' \
                     f'Average score: {self.average_int}<br>' \
                     f'Recommendation: {self.supervisor_comments}.<br><br>' \
                     f'For any question or clarification about this appraisal, ' \
                     f'do not hesitate to contact the HR office.<br>' \
                     f'<br>Regards,' \
                     f'<br> Nationwide HR'
        template.write({'email_to': self.employee_email,
                        'subject': f'PERFORMANCE APPRAISAL-{self.evaluation_from}-{self.evaluation_end}-{self.year}-{self.employee_name}',
                        'body_html': email_body})
        # Send the email
        template.send_mail(self.id, force_send=True)


# -------------------------------------------------------------------------------------------------------


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    probation_state = fields.Selection([('on', 'On Probation'), ('terminated', 'Probation Terminated'),
                                        ('extended', 'Probation Extended'), ('hired', 'Hired')], readonly=False)

    def appraisal_history_view(self):
        box = self.env['appraisal.history'].search([('employee_name', '=', self.name)])
        if box:
            return {
                'name': 'Employee Appraisal History',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'appraisal.history',
                'domain': [('employee_name', '=', self.name)],
            }
        else:
            raise ValidationError('There is no appraisal history for this employee')

    def probation_history(self):
        box = self.env['probation'].search([('employee_name', '=', self.name)])
        if box:
            self.ensure_one()
            return {
                'name': 'Probation History',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'probation',
                'domain': [('employee_name', '=', self.name)],
            }
        else:
            raise ValidationError('There is no Probation history for this employee')
