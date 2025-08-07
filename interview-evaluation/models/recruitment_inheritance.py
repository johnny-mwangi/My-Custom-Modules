from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError
from pytz import timezone

fixed_timezone = 'Africa/Nairobi'


class RecruitmentInheritance(models.Model):
    _inherit = 'hr.applicant'

    interviewers = fields.Many2many('hr.employee', string='Interviewers', required=True)
    interview_date = fields.Datetime(string='Interview Date', required=True)
    attachment = fields.Binary('Attachment(CV)')
    state = fields.Selection([('new', 'New'),
                              ('first', 'First Interview'),
                              ('hr_feedback', 'HR Feedback'),
                              ('background', 'Background Check'),
                              ('md', 'MD Evaluation'),
                              ('done', 'Closed'),
                              ('reject', 'Rejected')],
                             string='Stages', default='new', tracking=True)
    hod_recommendation = fields.Selection([('shortlist', 'Shortlisted'),
                                           ('not_list', 'Not Shortlisted')], string='HOD Recommendation')
    hod_remarks = fields.Text('HOD Comments')
    hr_recommendation = fields.Selection([('recommend', 'Recommend'),
                                          ('not_recommend', 'Not Recommended')], string='HR Recommendation')
    hr_remarks = fields.Text('HR Comments')
    md_remarks = fields.Text('MD Comments')
    interviews_done = fields.Integer(compute='number_of_interviews')
    background_comments = fields.Text('Background Check Findings')
    decline_reason = fields.Text('Decline Reason', readonly=True)
    comments = fields.Text('Background Findings', readonly=True)
    name = fields.Char("Subject / Application Name", required=False,
                       help="Email subject for applications sent via email")
    type_id = fields.Many2one('hr.recruitment.degree', "Level of Education")
    is_online = fields.Boolean(string='Online Interview?')
    meeting_link = fields.Text(string='Meeting Link')

    def action_submit_background(self):
        if self.env.user.login == 'hr@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Remarks',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval.candidate',
                'target': 'new',
                'view_id': self.env.ref('interview-evaluation.hr_background_check').id,
                'context': {
                    'interview_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not allowed to perform this action')

    def number_of_interviews(self):
        for views in self:
            interviews = self.env['interview.questions'].search([('interviewee', '=', views.partner_name)])
            views.interviews_done = len(interviews)

    def open_interviews(self):
        return {
            'name': 'Interviews Conducted',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'interview.questions',
            'domain': [('interviewee', '=', self.partner_name)],
        }

    def create_interview_forms(self):
        self.state = 'first'
        self.invite_email()
        created_interview = self.env['interview.questions']
        for environment in self:
            for line in environment.interviewers:
                interviews = self.env['interview.questions'].create({
                    'interviewee': environment.partner_name,
                    'interviewer': line.name,
                    'email': line.work_email,
                    'job_position': environment.job_id.name,
                    'department_id': environment.department_id.display_name,
                    'education_background': environment.type_id.name,
                    'cv': environment.attachment,
                    'interview_date': environment.interview_date,
                    'hod': environment.department_id.manager_id.name
                })
                template = self.env.ref('interview-evaluation.interview_evaluation_mail_template')
                email_body = f'Dear {line.name},<br><br>' \
                             f'Kindly note that you have been selected to be ' \
                             f'interviewing {environment.partner_name}, ' \
                             f'for  {environment.job_id.name} position in {environment.department_id.display_name} ' \
                             f'department.<br><br>' \
                             f'The interview will be held on' \
                             f' {environment.interview_date + timedelta(minutes=180)}.<br><br>' \
                             f'Click the link below to start the evaluation <br>' \
                             f'<br>https://odoo.neiltd.com' \
                             f'interview.login&view_type=form&cids=1%2C2&menu_id=851' \

                template.write({'email_to': line.work_email,
                                'subject': f'Interview Evaluation Notification',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)

                for skill in environment.job_id.position_skills:
                    skills = self.env['interview.skills'].create({
                        'name': skill.name,
                        'score': 0,
                        'skills_id': interviews.id
                    })
                    print('part 2 done')
            created_interview += interviews
        return created_interview

    def submit_comments(self):
        item_id = self.env.context.get('user_name')

        if item_id == self.department_id.manager_id.name:
            return {
                'name': 'Remarks',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval.candidate',
                'target': 'new',
                'view_id': self.env.ref('interview-evaluation.hod_approval').id,
                'context': {
                    'interview_id': self.id,
                },
            }
        else:
            raise ValidationError('Please make sure you are logged in as HOD')

    def hr_feedback_submit(self):
        if self.env.user.login == 'hr@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Remarks',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval.candidate',
                'target': 'new',
                'view_id': self.env.ref('interview-evaluation.hr_approval_feedback').id,
                'context': {
                    'interview_id': self.id,
                },
            }
        else:
            raise ValidationError('Only HR department can submit the recommendation')

    def md_feedback(self):
        if self.env.user.login == 'topman@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Remarks',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approval.candidate',
                'target': 'new',
                'view_id': self.env.ref('interview-evaluation.md_approval_feedback').id,
                'context': {
                    'interview_id': self.id,
                },
            }
        else:
            raise ValidationError('Access denied')

    # Emails from transient models
    # MD approval
    def send_md_email(self):
        template = self.env.ref('interview-evaluation.interview_evaluation_mail_template')
        email_body = f'Dear HR,<br><br>' \
                     f'Kindly note that MD ' \
                     f'has approved the selection of {self.partner_name} .' \
                     f'for  {self.job_id.name} position <br><br>' \
                     f'Click the link below to review <br>' \
                     f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=hr.applicant' \
                     f'<br><br>Regards,' \
                     f'<br><br> Managing Director'
        template.write({'email_to': 'hr@neiltd.com,admin@neiltd.com',
                        'subject': f'MD Selection',
                        'body_html': email_body})
        # template.send_mail(self.id, force_send=True)

    # HOD Submit
    def head_of_dep(self):
        template = self.env.ref('interview-evaluation.interview_evaluation_mail_template')
        email_body = f'Dear HR,<br><br>' \
                     f'Kindly note that {self.department_id.manager_id.name} head of' \
                     f' {self.department_id.display_name} ' \
                     f'has submitted the recommendation for the interview conducted on {self.interview_date}.' \
                     f'for  {self.job_id.name} position <br><br>' \
                     f'Click the link below to review <br><br>' \
                     f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=hr.applicant' \
                     f'<br><br>Regards,' \
                     f'<br><br> {self.department_id.manager_id.name}'
        template.write({'email_to': 'hr@neiltd.com,admin@neiltd.com',
                        'subject': f'HOD Feedback Submitted',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    # HR Submit
    def hr_submit(self):
        template = self.env.ref('interview-evaluation.interview_evaluation_mail_template')
        email_body = f'Dear Managing Director,<br><br>' \
                     f'Kindly note that HR ' \
                     f'has submitted a recommendation for the interview of {self.partner_name} conducted on {self.interview_date}.' \
                     f'for  {self.job_id.name} position <br><br>' \
                     f'Click the link below to review <br><br>' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=hr.applicant' \
                     f'<br><br>Regards,' \
                     f'<br><br> Nationwide HR'
        template.write({'email_to': 'niraj@neiltd.com',
                        'subject': f'Interview Evaluation Approval Request',
                        'body_html': email_body})
        # template.send_mail(self.id, force_send=True)

    # MD Reject
    def md_reject_candidate(self):
        template = self.env.ref('interview-evaluation.interview_evaluation_mail_template')
        email_body = f'Dear HR,<br><br>' \
                     f'Kindly note that MD ' \
                     f'has declined the selection of {self.partner_name} .' \
                     f'for  {self.job_id.name} position <br><br>' \
                     f'Click the link below for more details <br><br>' \
                     f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=hr.applicant' \
                     f'<br><br>Regards,' \
                     f'<br><br> Managing Director'
        template.write({'email_to': 'hr@neiltd.com,admin@neiltd.com',
                        'subject': f'Candidate Rejected',
                        'body_html': email_body})
        # template.send_mail(self.id, force_send=True)

    def invite_email(self):
        interview_date_with_offset = self.interview_date + timedelta(minutes=180)
        formatted_date = interview_date_with_offset.strftime('%A, %B %d, %Y at %I:%M %p')
        if not self.is_online:
            template = self.env.ref('interview-evaluation.interview_evaluation_mail_template')
            email_body = f'<i>Hello {self.partner_name},<br><br>' \
                         f'I refer to your application for the position of <u><b>{self.job_id.name}</b></u> <br><br>' \
                         f'As agreed during our phone call, I would like to invite you to attend an in-person' \
                         f' interview on <b><u>{formatted_date}</u></b> ' \
                         f'at our head office Nationwide Electrical ' \
                         f'Industries Ltd, located In Nairobi, Ruaraka, Road 1, Off Baba Dogo Rd. ' \
                         f'opposite Dawa Sciences. <br><br>' \
                         f'You will have an interview with the department head & Human resources representative. ' \
                         f'The interview will last about 30 minutes.<br><br>' \
                         f'We look forward to seeing you.<br><br>' \
                         f'In case of any clarification don’t hesitate to contact me.<br><br>' \
                         f'Location: https://g.page/nationwide-electrical-industries?share <br><br></i>' \
                         f'<br><b>Regards</b>,' \
                         f'<br><br><b> Nationwide Admin<b><br><br>'
            template.write({'email_to': self.email_from,
                            'subject': f'INTERVIEW INVITATION',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
        else:
            template = self.env.ref('interview-evaluation.interview_evaluation_mail_template')
            email_body = f'<i>Hello {self.partner_name},<br><br>' \
                         f'I refer to your application for the position of <u><b>{self.job_id.name}</b></u> <br><br>' \
                         f'As agreed during our phone call, I would like to invite you to attend an online' \
                         f' interview on <b><u>{formatted_date}</u>.</b> ' \
                         f'Please used the link below to the interview:<br>' \
                         f'<a href="{self.meeting_link}">{self.meeting_link}</a>' \
                         f'<br>' \
                         f'You will have an interview with the department head & Human resources representative. ' \
                         f'The interview will last about 30 minutes.<br><br>' \
                         f'We look forward to meeting you.<br><br>' \
                         f'In case of any clarification don’t hesitate to contact me.<br><br></i>' \
                         f'<br><b>Regards</b>,' \
                         f'<br><br><b> Nationwide Admin<b><br><br>'
            template.write({'email_to': self.email_from,
                            'subject': f'ONLINE INTERVIEW INVITATION',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)

    def regret_email(self):
        interview_date_with_offset = self.interview_date + timedelta(minutes=180)
        formatted_date = interview_date_with_offset.strftime('%A, %B %d, %Y at %I:%M %p')
        template = self.env.ref('interview-evaluation.interview_evaluation_mail_template')
        email_body = f'<i>Dear Candidate,<br><br>' \
                     f'Thank you for your interest in the position  of <u><b>{self.job_id.name}</b></u>, ' \
                     f'with our organization and the personal interview held with you at our offices on ' \
                     f'<b>{formatted_date}</b>. We' \
                     f'extend our sincere apologies for the time is has taken to provide you with feedback. This was' \
                     f' due to the extensive number of candidates we had to review and our internal  ' \
                     f'process therein. <br>' \
                     f'We appreciate the opportunity to interact with you and learn about your skills and experiences.' \
                     f' Unfortunately we shall not be proceeding with your application as we were ' \
                     f'able to identify a candidate who had more exposure and capabilities to meet the demands of the ' \
                     f'role. That aside we would like to request to retain your profile in our data ' \
                     f'base and refer to the same in the event we have a role applying to you. If you would not want' \
                     f' us to retain the profile kindly let us know so that we may apply our deletion ' \
                     f' process in line with the data protection act 2019. <br><br>' \
                     f'We wish you all the best in your future endeavors.<br>' \
                     f'<b>Regards,</b><br>' \
                     f'<b>Nationwide Admin</b>'
        template.write({'email_to': self.email_from,
                        'subject': f'RE: UPDATE ON INTERVIEW',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)


class DeclineReason(models.TransientModel):
    _name = 'approval.candidate'
    _description = 'Approval And Decline Reasons'

    approval_comments = fields.Text('Remarks')
    comments = fields.Text('Comment')
    hr_recommendation = fields.Selection([('recommend', 'Recommend'),
                                          ('not_recommend', 'Not Recommended')], string='Recommendation')
    hod_recommendation = fields.Selection([('shortlist', 'Shortlisted'),
                                           ('not_list', 'Not Shortlisted')], string='Recommendation')

    def md_reject(self):
        item_id = self.env.context.get('interview_id')
        item = self.env['hr.applicant'].browse(item_id)
        item.md_reject_candidate()
        return item.write(
            {'decline_reason': self.approval_comments, 'md_remarks': self.approval_comments,  'state': 'hr_feedback'})

    def hr_reject(self):
        item_id = self.env.context.get('interview_id')
        item = self.env['hr.applicant'].browse(item_id)
        item.regret_email()
        return item.write(
            {'decline_reason': self.comments, 'hr_remarks': self.comments, 'state': 'reject', 'active': False})

    def submit_hod(self):
        item_id = self.env.context.get('interview_id')
        item = self.env['hr.applicant'].browse(item_id)
        item.head_of_dep()
        return item.write(
            {'hod_remarks': self.approval_comments, 'state': 'hr_feedback',
             'hod_recommendation': self.hod_recommendation})

    def submit_hr(self):
        item_id = self.env.context.get('interview_id')
        item = self.env['hr.applicant'].browse(item_id)
        if self.hr_recommendation == 'recommend':
            return item.write({'hr_remarks': self.approval_comments, 'state': 'background',
                               'hr_recommendation': self.hr_recommendation})

        else:
            item.regret_email()
            return item.write({'state': 'reject', 'active': False})

    def approve_md(self):
        item_id = self.env.context.get('interview_id')
        item = self.env['hr.applicant'].browse(item_id)
        item.send_md_email()
        return item.write({'md_remarks': self.approval_comments, 'state': 'done'})

    def action_approve_background(self):
        item_id = self.env.context.get('interview_id')
        item = self.env['hr.applicant'].browse(item_id)
        item.hr_submit()
        return item.write({'comments': self.comments, 'state': 'md'})

    def submit_interview(self):
        item_id = self.env.context.get('interview_id')
        item = self.env['interview.questions'].browse(item_id)
        item.skills_score_function()
        return item.write({'remarks': self.comments, 'state': 'done'})

    def submit_interview_hod(self):
        item_id = self.env.context.get('interview_id')
        item = self.env['interview.questions'].browse(item_id)
        item.skills_score_function()
        main_record = self.env['hr.applicant'].search(
            [('partner_name', '=', item.interviewee), ('job_id.name', '=', item.job_position), ('state', '=', 'first')], limit=1)
        main_record.state = 'hr_feedback'
        main_record.hod_recommendation = self.hod_recommendation
        main_record.hod_remarks = self.comments
        main_record.head_of_dep()
        return item.write({'remarks': self.comments, 'state': 'done'})
