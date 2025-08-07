from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError
from pytz import timezone
fixed_timezone = 'Africa/Nairobi'
rates = [
    ('0', 0),
    ('1', 1),
    ('2', 2),
    ('3', 3),
    ('4', 4),
]


class InterviewQuestion(models.Model):
    _name = "interview.questions"
    _description = 'Interview Question Model'
    _rec_name = 'interviewee'

    # Recruitment Details
    interviewee = fields.Char('Applicant Name', readonly=True)
    interviewer = fields.Char(string='Interviewer', readonly=True)
    job_position = fields.Char(string='Job Position', readonly=True)
    department_id = fields.Char(string='Department', readonly=True)
    education_background = fields.Char(string='Education', readonly=True)
    cv = fields.Binary(string='CV Attachment', readonly=True)
    hod = fields.Char(string='HOD', readonly=True)
    related_skills = fields.One2many('interview.skills', 'skills_id', string='Skills Rating')

    # Interview Question
    leadership = fields.Selection(rates, "Leadership Skills", readonly=False)
    education = fields.Selection(rates, "Education Background", default='0')
    work_experience = fields.Selection(rates, "Work Experience", default='0')
    verbal_communication = fields.Selection(rates, "Verbal Communication", default='0')
    technical_skills = fields.Selection(rates, "Technical Skills", default='0')
    details_attention = fields.Selection(rates, "Attention To Details", default='0')
    stress_tolerance = fields.Selection(rates, "Stress Tolerance", default='0')
    interpersonal_skills = fields.Selection(rates, "Interpersonal Skills", default='0')
    professional_demeanor = fields.Selection(rates, "Profession Demeanor", default='0')
    organization_fit = fields.Selection(rates, "Organization Fit", default='0')
    team_player = fields.Selection(rates, "Team Player", default='0')
    interview_date = fields.Datetime('Interview Time', readonly=True)
    email = fields.Char('Email', readonly=True)
    skills_score = fields.Float(string='Skills Score')
    interview_score = fields.Float('Interview Score', compute='_compute_amount')
    one_star = fields.Selection(rates, 'one Star', readonly=True, default='1')
    tow_star = fields.Selection(rates, '2 Star', readonly=True, default='2')
    three_star = fields.Selection(rates, '3 Star', readonly=True, default='3')
    four_star = fields.Selection(rates, '4 Star',  readonly=True, default='4')
    zero_star = fields.Selection(rates, '0 Star',  readonly=True, default='0')

    # Remarks
    suggestion = fields.Selection([('train', 'Train'), ('hire', 'Hire'), ('dismiss', 'Dismiss')], string='Suggestion')
    remarks = fields.Text(string='Remarks')
    state = fields.Selection([('new', 'Pending Evaluation'), ('done', 'Done')], default='new', string='Status')

    @api.depends('leadership', 'education', 'work_experience', 'verbal_communication', 'technical_skills',
                 'organization_fit',
                 'details_attention', 'stress_tolerance', 'interpersonal_skills', 'professional_demeanor',
                 'team_player')
    def _compute_amount(self):
        for record in self:
            leadership_value = int(record.leadership)
            education_value = int(record.education)
            work_value = int(record.work_experience)
            communication_value = int(record.verbal_communication)
            technical_value = int(record.technical_skills)
            fit_value = int(record.organization_fit)
            attention_value = int(record.details_attention)
            stress_value = int(record.stress_tolerance)
            personal_value = int(record.interpersonal_skills)
            professional_value = int(record.professional_demeanor)
            team_value = int(record.team_player)

            total = leadership_value + education_value + work_value + communication_value + team_value + technical_value + fit_value + attention_value + stress_value + personal_value + professional_value
            record.interview_score = (total/44) * 100

    def submit_evaluation(self):
        self.state = 'done'
        template = self.env.ref('interview-evaluation.interview_evaluation_mail_template')
        email_body = f'Dear HR,<br><br>' \
                     f'Kindly note that {self.interviewer} ' \
                     f'has submitted the interview evaluation of {self.interviewee} .' \
                     f'for  {self.job_position} position <br><br>' \
                     f'Click the link below for more details <br><br>' \
                     f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=interview.questions' \
                     f'<br><br>Regards,' \
                     f'<br><br> {self.interviewer}'
        template.write({'email_to': 'hr@neiltd.com',
                        'subject': f'MD Selection',
                        'body_html': email_body})
        # template.send_mail(self.id, force_send=True)

    def fill_remarks(self):
        item_id = self.env.context.get('user_name')
        if item_id == self.hod:
            return {
                'name': 'HOD Remarks',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval.candidate',
                'target': 'new',
                'view_id': self.env.ref('interview-evaluation.interview_hod_remarks_per_interview').id,
                'context': {
                    'interview_id': self.id,
                },
            }
        else:
            return {
                'name': 'Interviewer Remarks',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval.candidate',
                'target': 'new',
                'view_id': self.env.ref('interview-evaluation.interview_remarks_per_interview').id,
                'context': {
                    'interview_id': self.id,
                },
            }

    def skills_score_function(self):
        skills = self.env['interview.skills'].search([('skills_id', '=', self.id)])
        if skills:
            total_score = sum(record.score_integer for record in skills)
            evaluate = (total_score / (len(skills) * 4)) * 100
            self.skills_score = evaluate
        else:
            self.skills_score = 0

    def send_reminder_email(self):
        print('The going is good')

        note = self.search([
            ('state', '=', 'new')
        ])
        if note:
            for notes in note:
                time = notes.interview_date - datetime.now()
                if timedelta(minutes=60) >= time > timedelta(minutes=1):
                    template = self.env.ref('interview-evaluation.interview_evaluation_mail_template')
                    email_body = f'Dear {notes.interviewer},<br>' \
                                 f'You are kindly reminded that you were selected to be ' \
                                 f'interviewing {notes.interviewee}, ' \
                                 f'for  {notes.job_position} position in {notes.department_id} ' \
                                 f'department.<br>' \
                                 f'The interview will be held on {notes.interview_date + timedelta(minutes=180)}.<br>' \
                                 f'Click the link below to start the evaluation <br>' \
                                 f'https://odoo.neiltd.com' \
                                 f'<br>Regards,' \
                                 f'<br> Nationwide HR'
                    template.write({'email_to': notes.email,
                                    'subject': f'Interview Evaluation Reminder',
                                    'body_html': email_body})
                    template.send_mail(self.id, force_send=True)
        else:
            print('no pending interview')


class SkillsMatrixInterview(models.Model):
    _name = "interview.skills"
    _description = 'Interview Skills Evaluation'

    name = fields.Char(string='Skill')
    score = fields.Selection(rates, "Interviewee Score", default='0')
    skills_id = fields.Many2one('interview.questions', string='Parent Interview')
    score_integer = fields.Integer('Integer Score', compute='get_integer_score')

    def get_integer_score(self):
        for record in self:
            if record.score:
                record.score_integer = int(record.score)
            else:
                record.score_integer = 0
