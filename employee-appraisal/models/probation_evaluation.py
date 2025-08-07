from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError

AVAILABLE_PRIORITIES = [
    ('0', 0),
    ('1', 1),
    ('2', 2),
    ('3', 3)
]


class ProbationForm(models.Model):
    _name = "probation"
    _description = 'Probation History Model'
    _rec_name = 'employee_name'

    employee_name = fields.Char(string='Employee Name', readonly=True)
    employee_email = fields.Char('Employee Email')
    department = fields.Char(string='Department', readonly=True)
    supervisor = fields.Char(string='Supervisor', readonly=True)
    probation_period = fields.Integer(string='Probation Month(s)')
    quantity_work = fields.Selection(AVAILABLE_PRIORITIES, "Quantity Of Work", default='0')
    quality_work = fields.Selection(AVAILABLE_PRIORITIES, "Quality Of Work", default='0')
    job_knowledge = fields.Selection(AVAILABLE_PRIORITIES, "Job Knowledge", default='0')
    relation = fields.Selection(AVAILABLE_PRIORITIES, "Relation With Supervisor", default='0')
    cooperation = fields.Selection(AVAILABLE_PRIORITIES, "Cooperation With Others", default='0')
    attendance = fields.Selection(AVAILABLE_PRIORITIES, "Attendance & Reliability", default='0')
    creativity = fields.Selection(AVAILABLE_PRIORITIES, "Initiative And Creativity", default='0')
    development = fields.Selection(AVAILABLE_PRIORITIES, "Capacity To Develop", default='0')
    average = fields.Float(string='Average Rating', compute='_compute_amount')
    average_int = fields.Integer(string='Average')
    remarks = fields.Text('Evaluation Remarks')
    evaluation_date = fields.Date(string='Appraisal Date', readonly=True, default=lambda self: fields.Date.today())
    state = fields.Selection([('new', 'New'), ('done', 'Done')])
    probation_state = fields.Selection([('new', 'Running'), ('expired', 'Expired'), ('extended', 'Extended'),
                                       ('hired', 'Hired')], 'Probation State')
    counter = fields.Integer('Probation:', readonly=True)
    probation_level = fields.Integer(string='Probation level')
    score_email = fields.Integer('Total Score', readonly=True)

    @api.depends('job_knowledge', 'quantity_work', 'quality_work', 'relation', 'cooperation',
                 'attendance', 'creativity', 'development')
    def _compute_amount(self):
        for record in self:
            knowledge_value = int(record.job_knowledge)
            quantity_work_value = int(record.quantity_work)
            quality_work_value = int(record.quality_work)
            relation_value = int(record.relation)
            cooperation_value = int(record.cooperation)
            attendance_value = int(record.attendance)
            creativity_value = int(record.creativity)
            development_value = int(record.development)
            total = knowledge_value + quality_work_value + quantity_work_value + relation_value + cooperation_value + attendance_value + creativity_value + development_value
            record.average = (total / 24) * 100

    def submit_probation(self):
        main = self.env['employee.probation'].search([('employee_name.name', '=', self.employee_name)])
        self.write({'state': 'done'})
        self.average_int = self.average
        main.write({'next_evaluation_date': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')})
        if self.counter == self.probation_period:
            bag = self.env['probation'].search([('employee_name', '=', self.employee_name),
                                                ('probation_level', '=', self.probation_level)])
            if bag:
                average_int_values = [record.average_int for record in bag]
                total_average_int = sum(average_int_values)
                evaluate = total_average_int / self.probation_period
                self.score_email = int(evaluate)
                if int(evaluate) < 50:
                    king = self.env['employee.probation'].search([('employee_name.name', '=', self.employee_name)])
                    main.contract_state = 'expired'
                    template = self.env.ref('employee-appraisal.mail_template_probation')
                    email_body = f'To HR,<br>' \
                                 f'Kindly note that probation evaluation for {self.employee_name}' \
                                 f' has been submitted by {self.supervisor}.<br>' \
                                 f'The employee score for the probation period is {int(evaluate)}<br>' \
                                 f'From the score the employees probation is terminated <br>' \
                                 f'<u>Supervisor Remarks</u><br>' \
                                 f'Comments: {king.extension_remarks}' \
                                 f'<br>Kind regards' \
                                 f'<br> {self.supervisor}'
                    template.write({'email_to': 'hr@neiltd.com',
                                    'subject': f'Probation Evaluation Submitted',
                                    'body_html': email_body})
                    # Send the email
                    template.send_mail(self.id, force_send=True)
                    employee_contract = self.env['hr.contract'].search([('employee_id.name', '=', self.employee_name)])
                    employee_contract.state = 'close'
                    bag = self.env['hr.employee'].search([('name', '=', self.employee_name)])
                    bag.probation_state = 'terminated'
                elif 50 <= int(evaluate) < 70:
                    main.contract_state = 'expired'
                    main.decision = 'on'
                    return {
                        'type': 'ir.actions.act_window',
                        'name': 'Extend The Probation Period',
                        'res_model': 'extend.probation',
                        'view_mode': 'form',
                        'target': 'new',
                        'view_id': self.env.ref('employee-appraisal.probation_extension_wizad').id,
                        'context': {
                            'probation_id': self.id,
                        },
                    }
                elif int(evaluate) > 70:
                    main.contract_state = 'hired'
                    main.decision = 'on'
                    return {
                        'type': 'ir.actions.act_window',
                        'name': 'Hire Recommendation',
                        'res_model': 'extend.probation',
                        'view_mode': 'form',
                        'target': 'new',
                        'view_id': self.env.ref('employee-appraisal.probation_extension_wizard_2').id,
                        'context': {
                            'probation_id': self.id,
                        },
                    }

        else:
            template = self.env.ref('employee-appraisal.mail_template_probation')
            email_body = f'To HR,<br>' \
                         f'Kindly note that probation evaluation for {self.employee_name}' \
                         f' has been submitted by {self.supervisor}.<br>' \
                         f'Supervisor comments: {self.remarks}.<br>' \
                         f'<br>Kind regards' \
                         f'<br> {self.supervisor}'
            template.write({'email_to': 'hr@neiltd.com',
                            'subject': f'Probation Evaluation Submitted',
                            'body_html': email_body})
            # Send the email
            template.send_mail(self.id, force_send=True)

    def email_to_employee(self):
        template = self.env.ref('employee-appraisal.mail_template_probation')
        email_body = f'Dear {self.employee_name},<br>' \
                     f'Following the probation evaluation done by your ' \
                     f'supervisor on {self.evaluation_date}<br>' \
                     f' The following are the HOD recommendations and average performance rating for the period.<br>' \
                     f'Average score: {self.average_int}<br>' \
                     f'Remarks: {self.remarks}.<br><br>' \
                     f'For any question or clarification about this evaluation, ' \
                     f'do not hesitate to contact the HR office.<br>' \
                     f'<br>Regards,' \
                     f'<br> Nationwide HR'
        template.write({'email_to': self.employee_email,
                        'subject': f'PERFORMANCE APPRAISAL-{self.evaluation_from}-{self.evaluation_end}-{self.year}-{self.employee_name}',
                        'body_html': email_body})
        # Send the email
        template.send_mail(self.id, force_send=True)

    def saving_average(self):
        bag = self.env['probation'].search([('employee_name', '=', self.employee_name),
                                            ('probation_level', '=', self.probation_level)])
        print('sending the final email')
        king = self.env['employee.probation'].search([('employee_name.name', '=', self.employee_name)])
        template = self.env.ref('employee-appraisal.mail_template_probation')
        email_body = f'To HR,<br>' \
                     f'Kindly note that probation evaluation for {self.employee_name}' \
                     f' has been submitted by {self.supervisor}.<br>' \
                     f'Supervisor comments: {self.remarks}.<br>' \
                     f'From the score the employee can be given a contract.' \
                     f' <br> <u>Supervisor Recommendations</u><br>' \
                     f'Hire Recommendation: {king.hire_remarks}<br>' \
                     f'Contract/Permanent: {king.hire_state}' \
                     f'<br>Kind regards' \
                     f'<br> {self.supervisor}'
        template.write({'email_to': 'info@neiltd.com',
                        'subject': f'Last Probation Evaluation for {self.employee_name}',
                        'body_html': email_body})
        # Send the email
        template.send_mail(self.id, force_send=True)


class EmployeeProbation(models.Model):
    _name = "employee.probation"
    _description = 'Main Probation Model'
    _rec_name = 'employee_name'

    employee_name = fields.Many2one('hr.employee', string='Employee Name', required=True)
    department = fields.Many2one('hr.department', string='Department', related='employee_name.department_id')
    supervisor = fields.Many2one('hr.employee', string='Supervisor', related='employee_name.parent_id')
    grade = fields.Selection([('grade1', 'Grade i'), ('grade2', 'Grade ii'), ('grade3', 'Grade iii')], string='Grade')
    designation = fields.Char(string='Designation', related='employee_name.job_title', readonly=True)
    extended_months = fields.Char(string='Probation Extension Months', readonly=True)
    date_joined = fields.Date('Start Date')
    end_date = fields.Date('End Date', compute='_compute_end_date')
    months_of_probation = fields.Integer(string='Probation Month(s)', required=True, default=3)
    next_evaluation_date = fields.Date('Next Date Of Evaluation', readonly=False)
    extension_date = fields.Date('Probation Extended On', readonly=True)
    counter = fields.Integer(compute='get_probation_done', string='Probation Done')
    counter_extended = fields.Integer(string='Probation extension')
    state = fields.Selection([('new', 'New'), ('done', 'Done')], default='new')
    contract_state = fields.Selection([('new', 'Running'), ('expired', 'Expired'), ('extended', 'Extended'),
                                       ('hired', 'Hired')], default='new')
    probation_level = fields.Integer(string='Probation level', default=1, readonly=True)
    extension_remarks = fields.Text('Extension Remarks')
    hire_remarks = fields.Text('Hire Remarks', readonly=True)
    hire_state = fields.Selection([('Permanent Employment', 'Permanent Employment'),
                                   ('Fixed Term Contract', 'Fixed Term Contract')], string='Hire Recommendation')
    decision = fields.Selection([('off', 'Off'), ('on', 'On')], default='off')
    contract_period = fields.Integer('Length of Contract (Months)', readonly=True)
    score_email = fields.Integer('Total Score', readonly=True)

    def update_email(self):
        bag = self.env['probation'].search([('employee_name', '=', self.employee_name.name),
                                            ('counter', '=', self.months_of_probation)])
        total = self.env['probation'].search([('employee_name', '=', self.employee_name.name),
                                              ('probation_level', '=', self.probation_level)])
        if bag:
            average_int_values = [record.average_int for record in total]
            total_average_int = sum(average_int_values)
            evaluate = total_average_int / self.months_of_probation
            if 50 <= int(evaluate) < 70:
                final_probation = self.env['probation'].search([('employee_name', '=', self.employee_name.name),
                                                                ('counter', '=', self.months_of_probation)])
                template = self.env.ref('employee-appraisal.mail_template_probation')
                email_body = f'To HR,<br><br>' \
                             f'{self.employee_name.name} in {self.department.display_name} department  ' \
                             f'had their final probation evaluation on {self.next_evaluation_date - timedelta(days=30)}.<br><br>' \
                             f'H.O.D:  {self.supervisor.name}.<br><br>' \
                             f'The following are remarks from the HODs Evaluation:<br><br>' \
                             f'Final Remarks: {final_probation.remarks}.<br><br>' \
                             f'Total score: {int(evaluate)}%<br><br>' \
                             f'Recommendation: {self.extension_remarks}<br><br>' \
                             f'Length Of Contract: {self.probation_period} months<br>' \
                             f'<br>Kind regards' \
                             f'<br> {self.supervisor.name}'
                template.write({'email_to': 'hr@neiltd.com, topman@neiltd.com',
                                'subject': f'Last Probation Evaluation for {self.employee_name.name}',
                                'body_html': email_body})
                # Send the email
                template.send_mail(self.id, force_send=True)
            elif int(evaluate) > 70:
                final_probation = self.env['probation'].search([('employee_name', '=', self.employee_name.name),
                                                                ('counter', '=', self.months_of_probation)])
                # ------Hire effect---------
                template = self.env.ref('employee-appraisal.mail_template_probation')
                email_body = f'To HR,<br><br>' \
                             f'{self.employee_name.name} in {self.department.display_name} department  had their ' \
                             f'final probation evaluation on {self.next_evaluation_date - timedelta(days=30)}.<br><br>' \
                             f'H.O.D:  {self.supervisor.name}.<br><br>' \
                             f'The following are remarks from the HODs Evaluation:<br><br>' \
                             f'Total score: {int(evaluate)}%<br><br>' \
                             f'Final Remarks: {final_probation.remarks}<br><br>' \
                             f'Recommendation: {self.hire_remarks}<br><br>' \
                             f'Contract/Permanent: {self.hire_state}<br><br>' \
                             f'Length Of Contract: {self.contract_period} months<br>' \
                             f'<br>Kind regards' \
                             f'<br> {self.supervisor.name}'
                template.write({'email_to': 'hr@neiltd.com, topman@neiltd.com',
                                'subject': f'Last Probation Evaluation for {self.employee_name.name}',
                                'body_html': email_body})
                # Send the email
                template.send_mail(self.id, force_send=True)
            elif int(evaluate) < 50:
                final_probation = self.env['probation'].search([('employee_name', '=', self.employee_name.name),
                                                                ('counter', '=', self.months_of_probation)])
                template = self.env.ref('employee-appraisal.mail_template_probation')
                email_body = f'To HR,<br><br>' \
                             f'{self.employee_name.name} in {self.department.display_name} department  ' \
                             f'had their final probation evaluation on {self.next_evaluation_date - timedelta(days=30)}.<br><br>' \
                             f'H.O.D:  {self.supervisor.name}.<br><br>' \
                             f'The following are remarks from the HODs Evaluation:<br><br>' \
                             f'Final Remarks: {final_probation.remarks}.<br><br>' \
                             f'Total score: {int(evaluate)}%<br><br>' \
                             f'<br>Kind regards' \
                             f'<br> {self.supervisor.name}'
                template.write({'email_to': 'hr@neiltd.com, topman@neiltd.com',
                                'subject': f'Last Probation Evaluation for {self.employee_name.name}',
                                'body_html': email_body})
                # Send the email
                template.send_mail(self.id, force_send=True)
        else:
            raise ValidationError('Sorry, the employee is still in probation')

    @api.depends('date_joined', 'months_of_probation')
    def _compute_end_date(self):
        for record in self:
            if record.date_joined:
                start_date = fields.Datetime.from_string(record.date_joined)
                probation_months = record.months_of_probation
                end_date = start_date + relativedelta(months=probation_months)
                record.end_date = fields.Datetime.to_string(end_date)
            else:
                record.end_date = False

    @api.depends('employee_name')
    @api.onchange('employee_name')
    def is_employee_there(self):
        honey = self.env['employee.probation'].search([('employee_name.name', '=', self.employee_name.name)])
        if honey:
            raise ValidationError('Employee already registered for probation')
        else:
            pass

    @api.depends('employee_name')
    @api.onchange('employee_name')
    def create_employee(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'hr@neiltd.com' or\
                self.env.user.login == 'topman@neiltd.com':
            pass
        else:
            raise ValidationError('Only HR can create employee')

    def make_decision(self):
        bag = self.env['probation'].search([('employee_name', '=', self.employee_name.name),
                                            ('probation_level', '=', self.probation_level)])
        if bag:
            average_int_values = [record.average_int for record in bag]
            total_average_int = sum(average_int_values)
            evaluate = total_average_int / self.months_of_probation
            if int(evaluate) < 50:
                pass
            elif 50 <= int(evaluate) < 70:
                self.score_email = int(evaluate)
                return {
                    'type': 'ir.actions.act_window',
                    'name': 'Extend The Probation Period',
                    'res_model': 'extend.probation',
                    'view_mode': 'form',
                    'target': 'new',
                    'view_id': self.env.ref('employee-appraisal.probation_extension_wizad_make').id,
                    'context': {
                        'make_id': self.id,
                    },
                }
            elif int(evaluate) > 70:
                self.score_email = int(evaluate)
                return {
                    'type': 'ir.actions.act_window',
                    'name': 'Hire Recommendation',
                    'res_model': 'extend.probation',
                    'view_mode': 'form',
                    'target': 'new',
                    'view_id': self.env.ref('employee-appraisal.probation_extension_wizard_2_make').id,
                    'context': {
                        'make_id': self.id,
                    },
                }

    def get_probation_done(self):
        for po in self:
            po_ids = self.env['probation'].search([('employee_name', '=', po.employee_name.name),
                                                   ('probation_level', '=', self.probation_level)])
            po.counter = len(po_ids)

    def send_reminder_and_update(self):
        note = self.search([
            ('next_evaluation_date', '<=', fields.Date.today() + timedelta(days=7)),
            ('state', 'in', ['new', 'extended'])
        ])
        for notes in note:
            template = self.env.ref('employee-appraisal.mail_template_probation_cron')
            email_body = f'Dear {notes.supervisor.name} ,<br>' \
                         f'Kindly note that your Probation evaluation for  {notes.employee_name.name}' \
                         f'is expected to be submitted on or before {notes.maintenance_date}.<br> ' \
                         f'Please perform and submit the evaluation to avoid any inconveniences.<br>' \
                         f'<br>Kind regards' \
                         f'<br> Nationwide IT'
            template.write({'email_to': notes.supervisor.work_email,
                            'subject': f'Upcoming Probation Evaluation For {notes.employee_name.name}',
                            'body_html': email_body})

            # Send the email
            template.send_mail(notes.id, force_send=True)

    @api.model
    def create(self, vals):
        vals['state'] = 'done'
        return super(EmployeeProbation, self).create(vals)

    def write(self, vals):
        if 'state' not in vals and self.state == 'new':
            vals['state'] = 'done'
        return super(EmployeeProbation, self).write(vals)

    def probation_history(self):
        history = self.env['probation'].search([('employee_name', '=', self.employee_name.name)])
        if history:
            self.ensure_one()
            return {
                'name': 'Probation History',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'probation',
                'domain': [('employee_name', '=', self.employee_name.name)],
            }
        else:
            raise ValidationError('There is no evaluation history for this employee')

    def do_probation_evaluation(self):
        item_id = self.env.context.get('default_name')
        head = self.supervisor.name
        if head == item_id:
            opening = self.env['probation'].search([('employee_name', '=', self.employee_name.name),
                                                    ('state', '=', 'new')], limit=1)
            if opening:
                self.ensure_one()
                return {
                    'name': 'Probation Evaluation',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'probation',
                    'res_id': opening.id,
                }
            else:
                for appraisal in self:
                    doc_vals = {
                        'employee_name': appraisal.employee_name.name,
                        'department': appraisal.department.display_name,
                        'supervisor': appraisal.supervisor.name,
                        'state': 'new',
                        'employee_email': appraisal.employee_name.work_email,
                        'counter': appraisal.counter + 1,
                        'probation_period': appraisal.months_of_probation,
                        'probation_level': appraisal.probation_level
                    }
                    new_appraisal = self.env['probation'].create(doc_vals)
                    return {
                        'name': 'Probation Evaluation',
                        'type': 'ir.actions.act_window',
                        'view_mode': 'form',
                        'res_model': 'probation',
                        'res_id': new_appraisal.id,
                    }
        else:
            raise ValidationError('You can not evaluate this employee')


class LogIn(models.TransientModel):
    _name = "login.probation"
    _description = 'Login Model probation'
    _rec_name = 'employee_name'

    employee_name = fields.Many2one('hr.employee', string='Name', required=True)
    security_pin = fields.Char(string='ID/Passport Number', required=True)

    def login_button_probation(self):
        box = self.env['hr.employee'].search([('name', '=', self.employee_name.name)])
        if self.security_pin == box.identification_id:
            return {
                'name': 'Probation Evaluation',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'employee.probation',
                'domain': [('supervisor', '=', self.employee_name.name)],
                'context': {
                    'default_name': self.employee_name.name,
                },
            }
        else:
            raise ValidationError('Invalid ID Number')


class ExtendProbation(models.TransientModel):
    _name = "extend.probation"
    _description = 'Extending Probation Model'

    probation_period = fields.Integer(string='Probation Month(s)', required=False)
    extension_remarks = fields.Text('Extension Remarks')
    hire_remarks = fields.Text('Hire Remarks')
    hire_state = fields.Selection([('Permanent Employment', 'Permanent Employment'),
                                   ('Fixed Term Contract', 'Fixed Term Contract')], string='Hire Recommendation')
    contract_period = fields.Integer('Length of Contract (Months)')

    def extend(self):
        item_id = self.env.context.get('probation_id')
        item = self.env['probation'].browse(item_id)
        box = self.env['employee.probation'].search([('employee_name.name', '=', item.employee_name)])
        bag = self.env['hr.employee'].search([('name', '=', item.employee_name)])
        box.contract_state = 'extended'
        box.months_of_probation = self.probation_period
        box.probation_level = box.probation_level + 1
        box.extension_remarks = self.extension_remarks
        box.decision = 'off'
        bag.probation_state = 'extended'
        template = self.env.ref('employee-appraisal.mail_template_probation')
        email_body = f'To HR,<br><br>' \
                     f'{item.employee_name} in {item.department} department  ' \
                     f'had their final probation evaluation on {item.evaluation_date}.<br><br>' \
                     f'H.O.D:  {item.supervisor}.<br><br>' \
                     f'The following are remarks from the HODs Evaluation:<br><br>' \
                     f'Final Remarks: {item.remarks}.<br><br>' \
                     f'Total score: {item.score_email}%<br><br>' \
                     f'Recommendation: {self.extension_remarks}<br><br>' \
                     f'Length Of Contract: {self.probation_period} months<br>' \
                     f'<br>Kind regards' \
                     f'<br> {item.supervisor}'
        template.write({'email_to': 'hr@neiltd.com, topman@neiltd.com',
                        'subject': f'Last Probation Evaluation for {item.employee_name}',
                        'body_html': email_body})
        # Send the email
        template.send_mail(self.id, force_send=True)

    def hire_employee(self):
        item_id = self.env.context.get('probation_id')
        item = self.env['probation'].browse(item_id)
        box = self.env['employee.probation'].search([('employee_name.name', '=', item.employee_name)])
        bag = self.env['hr.employee'].search([('name', '=', item.employee_name)])
        box.hire_remarks = self.hire_remarks
        box.hire_state = self.hire_state
        box.contract_period = self.contract_period
        box.decision = 'off'

        # ------Hire effect---------
        template = self.env.ref('employee-appraisal.mail_template_probation')
        email_body = f'To HR,<br><br>' \
                     f'{item.employee_name} in {item.department} department  ' \
                     f'had their final probation evaluation on {item.evaluation_date}.<br><br>' \
                     f'H.O.D:  {item.supervisor}.<br><br>' \
                     f'The following are remarks from the HODs Evaluation:<br><br>' \
                     f'Final Remarks: {item.remarks}.<br><br>' \
                     f'Total score: {item.score_email}%<br><br>' \
                     f'Recommendation: {self.hire_remarks}<br><br>' \
                     f'Contract/Permanent: {self.hire_state}<br><br>' \
                     f'Length Of Contract: {self.contract_period} months<br>' \
                     f'<br>Kind regards' \
                     f'<br> {item.supervisor}'
        template.write({'email_to': 'hr@neiltd.com, topman@neiltd.com',
                        'subject': f'Last Probation Evaluation for {item.employee_name}',
                        'body_html': email_body})
        # Send the email
        template.send_mail(self.id, force_send=True)
        bag.probation_state = 'hired'

    def extend_make(self):
        item_id = self.env.context.get('make_id')
        item = self.env['employee.probation'].browse(item_id)
        bag = self.env['hr.employee'].search([('name', '=', item.employee_name.name)])
        item.contract_state = 'extended'
        final_probation = self.env['probation'].search([('employee_name', '=', item.employee_name.name),
                                                        ('counter', '=', item.months_of_probation)])
        item.months_of_probation = self.probation_period
        item.probation_level = item.probation_level + 1
        item.extension_remarks = self.extension_remarks
        item.decision = 'off'
        bag.probation_state = 'extended'
        template = self.env.ref('employee-appraisal.mail_template_probation')
        email_body = f'To HR,<br><br>' \
                     f'{item.employee_name.name} in {item.department} department  had their ' \
                     f'final probation evaluation on {fields.Date.today()}.<br><br>' \
                     f'H.O.D:  {item.supervisor.name}.<br><br>' \
                     f'The following are remarks from the HODs Evaluation:<br><br>' \
                     f'Total score: {item.score_email}%<br><br>' \
                     f'Final Remarks: {final_probation.remarks}<br><br>' \
                     f'Recommendation: {self.extension_remarks}<br><br>' \
                     f'Length Of Contract: {self.probation_period} months<br>' \
                     f'<br>Kind regards' \
                     f'<br> {item.supervisor.name}'
        template.write({'email_to': 'hr@neiltd.com, topman@neiltd.com',
                        'subject': f'Last Probation Evaluation for {item.employee_name.name}',
                        'body_html': email_body})
        # Send the email
        template.send_mail(self.id, force_send=True)

    def hire_employee_make(self):
        item_id = self.env.context.get('make_id')
        item = self.env['employee.probation'].browse(item_id)
        bag = self.env['hr.employee'].search([('name', '=', item.employee_name.name)])
        item.hire_remarks = self.hire_remarks
        item.hire_state = self.hire_state
        item.contract_period = self.contract_period
        item.decision = 'off'
        bag.probation_state = 'hired'
        final_probation = self.env['probation'].search([('employee_name', '=', item.employee_name.name),
                                                        ('counter', '=', item.months_of_probation)])
        # ------Hire effect---------
        template = self.env.ref('employee-appraisal.mail_template_probation')
        email_body = f'To HR,<br><br>' \
                     f'{item.employee_name.name} in {item.department} department  had their ' \
                     f'final probation evaluation on {fields.Date.today()}.<br><br>' \
                     f'H.O.D:  {item.supervisor.name}.<br><br>' \
                     f'The following are remarks from the HODs Evaluation:<br><br>' \
                     f'Total score: {item.score_email}%<br>' \
                     f'Final Remarks: {final_probation.remarks}<br><br>' \
                     f'Recommendation: {self.hire_remarks}<br><br>' \
                     f'Contract/Permanent: {self.hire_state}<br><br>' \
                     f'Length Of Contract: {self.contract_period} months<br>' \
                     f'<br>Kind regards' \
                     f'<br> {item.supervisor.name}'
        template.write({'email_to': 'hr@neiltd.com, topman@neiltd.com',
                        'subject': f'Last Probation Evaluation for {item.employee_name.name}',
                        'body_html': email_body})
        # Send the email
        template.send_mail(self.id, force_send=True)


