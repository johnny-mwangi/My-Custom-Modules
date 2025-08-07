from odoo import api, fields, models, tools, http
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError
from odoo.http import request


class IncidentReportForm(models.Model):
    _name = "incident.report"
    _description = 'Incident Report Report Form'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = "id desc"
    _rec_name = 'incident_number'

    incident_number = fields.Char(string='Incident Number')
    title = fields.Char(string='Incident Title', required=True)
    incident_type = fields.Selection([('injury', 'Injury'), ('illness', 'Illness'),
                                      ('property_damage', 'Property Damage'), ('safety', 'Safety'),
                                      ('near_miss', 'Near Miss'), ('violence', 'Violence')],
                                     string='Incident Type', required=True)
    type_of_engagement = fields.Selection([('visitor', 'Visitor'), ('contractor', 'Contractor'), ('casual', 'Casual'),
                                           ('intern', 'Intern'), ('employee', 'Employee')], string='Type Of Engagement'
                                          , required=True)
    date_of_incident = fields.Datetime(string='Date Of Incident', required=True)
    reporting_date = fields.Date(string='Date Incident Was Reported', default=lambda self: fields.Date.today())
    reported_by = fields.Many2one('hr.employee', string='Reported By', required=True)
    area = fields.Many2one('maintenance.equipment', string='Area', required=True)
    probability_of_occurrence = fields.Selection([('high', 'High'), ('moderate', 'Moderate'), ('low', 'Low')],
                                                 string='Probability Of Occurrence', required=True)
    nature_of_injury = fields.Selection([('fatal', 'Fatal'), ('serious', 'Serious'), ('major', 'Major'),
                                         ('minor', 'Minor')], string='Nature Of Injury', required=True)
    object = fields.Char(string='Object that inflicted damage/Injury', required=True)
    location = fields.Char(string='Location', required=True)
    occurrence_type = fields.Selection([('accident', 'Accident'), ('nearmiss', 'Nearmiss'), ('incident', 'Incident')],
                                       string='Occurrence Type', required=True)
    body_part = fields.Char(string='Body Parts Affected', required=True)

    affected_name = fields.Char(string='Name', required=True)
    age = fields.Char(string='Age', required=True)
    home_phone = fields.Char(string='Home Phone Number', required=True)
    position = fields.Many2one('hr.job', string='Occupation/Position', required=False)
    home_address = fields.Char(string='Home Address', required=True)
    gender = fields.Selection([('female', 'Female'), ('male', 'Male'), ('other', 'Other')], string='Gender',
                              required=True)
    years_worked = fields.Integer(string='Year/s', required=True)
    months_worked = fields.Integer(string='Month/s', required=True)
    supervisor = fields.Many2one('hr.employee', string='Supervisor', required=False)
    supervisor_incharge = fields.Char(string='Supervisor', required=False)

    first_aid = fields.Char(string='First Aid Done by')
    basic_cause = fields.Selection([('personal_factor', 'Personal Factors'), ('job_factor', 'Job Factors')],
                                   string='Basic Causes', required=True)
    immediate_causes = fields.Selection([('substandard', 'substandard Acts/Actions'),
                                         ('substandard_condition', 'Substandard Condition')], string='Immediate Causes',
                                        required=True)
    investigated_by = fields.Char(string='Investigation Completed By', required=True)
    severity = fields.Selection([('major', 'Major'), ('serious', 'Serious'), ('minor', 'Minor')],
                                string='Severity', required=True)
    basic_cause_details = fields.Selection([('inadequate_leadership', 'Inadequate Leadership/Supervision'),
                                            ('inadequate_engineering', 'Inadequate Engineering'),
                                            ('inadequate_purchasing', 'Inadequate Purchasing'),
                                            ('inadequate_maintenance', 'Inadequate Maintenance'),
                                            ('inadequate_tools', 'Inadequate Tools/Equipment'),
                                            ('inadequate_work', 'Inadequate Work Standard'),
                                            ('wear_tear', 'Wear and Tear'),
                                            ('abuse_misuse', 'Abuse and/or Misuse')], string='Basic Causes(Details)'
                                           )
    basic_cause_details_personal = fields.Selection([('inadequate_capability', 'Inadequate Capability'),
                                                     ('lack_knowledge', 'Lack of knowledge and training'),
                                                     ('lack_skill', 'Lack of skill'),
                                                     ('stress', 'Stress'),
                                                     ('improper_motivation', 'Improper Motivation')],
                                                    string='Basic Causes(Details)')

    immediate_cause_details = fields.Selection(
        [('operating_without_authority', 'Operating equipment without authority'),
         ('failure_to_warn', 'Failure to warn'),
         ('failure_secure', 'Failure to secure'),
         ('operating_speed', 'Operating at improper speed'),
         ('making_inoperable', 'Making safety devices inoperable'),
         ('removing_safety_devices', 'Removing safety devices'),
         ('using_defective', 'Using defective equipment'),
         ('failure_use_ppe', 'Failure to use PPE'),
         ('improper_placement', 'Improper Placement'),
         ('improper_lifting', 'Improper lifting'),
         ('improper_position', 'Improper position for task'),
         ('servicing_in_operation', 'Servicing equipment in operation'),
         ('horseplay', 'Horseplay'),
         ('under_influence', 'Under influence of alcohol and/or other substances')
         ], string='Immediate Causes(Details)')
    immediate_cause_details_substandard = fields.Selection([('inadequate_guards', 'Inadequate guard or barriers'),
                                                            ('inadequate_protection', 'Inadequate or improper '
                                                                                      'protective equipment'),
                                                            ('defective_tool', 'Defective tools, equipment or'
                                                                               'materials'),
                                                            ('congestion', 'Congestion or restricted action'),
                                                            ('warning_system', 'Inadequate warning system'),
                                                            ('fire_explosion', 'Fire and explosion hazard'),
                                                            ('poor_housekeeping', 'Poor housekeeping,disorder'),
                                                            ('environment_condition', 'Hazardous environmental '
                                                                                      'condition, gases,smoke, dust, '
                                                                                      'fumes'),
                                                            ('noise', 'Noise exposure'),
                                                            ('radiation', 'Radiation exposure'),
                                                            ('temperature', 'High or low temperature exposure'),
                                                            ('illumination', 'Inadequate or excess illumination'),
                                                            ('ventilation', 'Inadequate ventilation')],
                                                           string='Immediate Causes(Details)')

    description_of_event = fields.Text(string='Describe How The Event Occurred', required=True)
    root_cause = fields.Text(string='Root Cause', required=True, tracking=True)
    correction = fields.Text(string='Correction', required=True, tracking=True)
    corrective_action = fields.Text(string='Corrective Action', required=True, tracking=True)
    training_required = fields.Boolean(string='Training Required', required=True)
    attachment = fields.Binary(string='Attachment', required=False)
    hr_comments = fields.Text(string='HR Comments', required=False, tracking=True)
    state = fields.Selection([('new', 'Draft'), ('verification', 'Verification'), ('approved', 'Approved')],
                             default='new', tracking=True)
    training_topic = fields.Char(string='Training Topic')
    approval_deadline = fields.Datetime(string='Verification Deadline')
    verification_time = fields.Datetime(string='Verification Time')

    def action_submit_report(self):
        self.state = 'verification'
        self.incident_number = self.env['ir.sequence'].next_by_code('incident.sequence')
        self.approval_deadline = datetime.now() + timedelta(hours=24)
        template = self.env.ref('incident_report.mail_template_incident_report')
        if self.training_required:
            training = 'Yes'
        else:
            training = 'No'
        if template:
            email_body = f"""
                            Dear HR,<br>
                            An  incident happened at {self.location} which was  reported on 
                            {self.reporting_date}. <br>
                            <b>Name of person affected:</b> {self.affected_name}<br>
                            <b>Area: </b> {self.area.name}<br>
                            <b>Location:</b> {self.location}<br>
                            <b>Designation:</b> {self.position.name}<br><br>
                            <b>Description of how the incident occurred:</b><br>
                            {self.description_of_event}<br><br>
                            <b>Root Cause:</b> <br>
                            {self.root_cause}<br><br>
                            <b>Correction:</b><br>
                            {self.correction}<br><br>
                            <b>Corrective Action:</b><br>
                            {self.corrective_action}<br>
                            <b>Training Required:</b> {training}<br><br>
                            The verification of this incident will be due on: 
                            {self.approval_deadline + timedelta(hours=3)}<br>
                            Click the link below for more information:<br>
                            <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=incident.report">
                            View Report</a>
                            """
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'hr@neiltd.com, admin@neiltd.com, rakhi@neiltd.com, ims@neiltd.com',
                            'subject': 'Incident Report Submitted',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        if self.training_required:
            template = self.env.ref('incident_report.mail_template_incident_report')
            if template:
                email_body = f"""
                                To HR Team,<br>
                                Note that following the Accident/Incident that happened on 
                                {self.date_of_incident + timedelta(hours=3)} at {self.location}<br>
                                The following employee requires training on {self.training_topic}<br>
                                Affected Person: {self.affected_name}
                                """
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'hr@neiltd.com, admin@neiltd.com',
                                'subject': 'Incident Report Training Request',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)

    def action_verify_report(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'hr@neiltd.com':
            return {
                'name': 'Verify Incident Report',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'incident.wizards',
                'view_id': self.env.ref('incident_report.incident_report_verification_form').id,
                'target': 'new',
                'context': {
                    'report_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not allowed to verify an incident report')

    def send_rejection_email(self):
        template = self.env.ref('incident_report.mail_template_incident_report')
        if template:
            email_body = f"""
                             To {self.reported_by.name},<br>
                             The HR department has rejected your incident report of number
                             {self.incident_number}.<br>
                             Comments: {self.hr_comments}<br>
                             Click the link below for more information:<br>
                             <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=incident.report">
                             View Incident</a>
                            """
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': self.reported_by.work_email,
                            'subject': 'Incident Report Rejected',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
