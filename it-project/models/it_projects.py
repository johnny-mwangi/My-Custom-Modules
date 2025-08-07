from odoo import api, fields, models, tools, SUPERUSER_ID, _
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


class ItProjectManagement(models.Model):
    _name = "it.project"
    _description = 'IT Project Management'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'project_name'
    _order = "id desc"

    project_name = fields.Char(string='Project Name')
    assigned_to = fields.Many2one('hr.employee', string='Assigned To', readonly=True)
    priority = fields.Selection([('high', 'High Priority'), ('medium', 'Medium'),
                                 ('low', 'Low Priority')],
                                string='Project Priority', readonly=True)
    start_date = fields.Datetime(string='Start Date', readonly=True)
    release_date = fields.Datetime(string='Set Deadline', readonly=True)
    stages = fields.Selection([('new', 'Pending Assignment'),
                               ('assigned', 'Project Assigned'),
                               ('in_progress', 'In Progress'),
                               ('alpha', 'Alpha Test'),
                               ('better', 'Beta Test'),
                               ('client', 'Client Approval'),
                               ('done', 'Release')], default='new',
                              string='Project Stage', tracking=True)
    time_stage = fields.Selection([('on_time', 'Timely'), ('late', 'Delayed')], default='on_time', string='Release')
    hod_approval_alpha = fields.Text('HOD Approval Comments Alpha', tracking=True, readonly=True)
    hod_approval_beta = fields.Text('HOD Approval Comments Beta', tracking=True, readonly=True)
    aap_advantages = fields.Text('Additional Advantages')
    client_department = fields.Many2one('hr.department', string="Client Department",
                                        related='process_owner.department_id')
    client_approval = fields.Text('Client Feedback', tracking=True, readonly=True)
    process_owner = fields.Many2one('hr.employee', string='Process Owner')
    project_rating = fields.Selection(AVAILABLE_PRIORITIES, "Project Rating", default='0')
    paper_impact = fields.Char('Paper Impact (Papers per annum)')
    efficient = fields.Char('Improve Efficiency (Hrs per annum)')
    app_manual = fields.Binary('Application Manual')
    link = fields.Text(string='Link to App')
    milestone = fields.One2many('it.project.milestone',  'track_id', string="Milestone Track")
    description = fields.Text('App Description')
    client_meeting = fields.Text('Client Meeting Findings')
    meeting_date = fields.Datetime('Meeting Time')
    completion_date = fields.Datetime('Completion Date', readonly=True, tracking=True)
    client_approval_date = fields.Date('Client Approval Date', readonly=True, tracking=True)
    delay = fields.Float(string='Delay time(Hrs)', compute='timer_check')
    request = fields.Selection([('new', 'New'), ('sent', 'Sent')], default='new', string='Assign Request')

    @api.returns('self')
    def _default_stage(self):
        return self.env['it.project.stage'].search([], limit=1)

    # field itself
    stage_id = fields.Many2one('it.project.stage', string='Stage', ondelete='restrict', tracking=True,
                               group_expand='_read_group_stage_ids', default=_default_stage, copy=False)

    stage_id_view = fields.Char(string='Stages Name', related='stage_id.name')


    @api.model
    def _read_group_stage_ids(self, stages, domain, order):
        """ Read group customization in order to display all the stages in the
            kanban view, even if they are empty
        """
        stage_ids = stages._search([], order=order, access_rights_uid=SUPERUSER_ID)
        return stages.browse(stage_ids)

    def send_email_on_save(self):
        self.request = 'sent'
        template = self.env.ref('it-project.mail_template_IT')
        email_body = f'To IT HOD ,<br>' \
                     f'Kindly note that {self.project_name} IT task that is pending assignment. <br>' \
                     f'Click the link below to assign the project.' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=it.project' \
                     f'<br>Kind regards'
        template.write({'email_to': 'info@neiltd.com, itadmin@neiltd.com', 'subject': f'IT Task Pending Assign',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'IT Task Pending Assign')

    @api.depends('release_date', 'completion_date')
    def timer_check(self):
        for record in self:
            if record.completion_date and record.release_date:
                time_difference = (record.completion_date - record.release_date).total_seconds() / 3600.0
                record.delay = time_difference
            else:
                record.delay = 0.0

    def view_stages_id(self):
        return {
            'name': 'Project Stages',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'it.project.stage',
        }

    def assign_project(self):
        if self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Assign Project',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'assign',
                'target': 'new',
                'view_id': self.env.ref('it-project.assign_project_wizard').id,
                'context': {
                    'project_id': self.id,
                },
            }
        else:
            raise ValidationError('OYou are not allowed to assign projects')

    def approve_rate_app(self):
        return {
            'name': 'Rate Project',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'approve.project',
            'target': 'new',
            'view_id': self.env.ref('it-project.approve_rate_project').id,
            'context': {
                'project_id': self.id,
            },
        }

    def start_project(self):
        self.stages = 'in_progress'
        pro_id = self.env['it.project.stage'].search([('sequence', '=', 3)])
        self.stage_id = pro_id.id

    def approve_project(self):
        # Notification email
        self.stages = 'alpha'
        pro_id = self.env['it.project.stage'].search([('sequence', '=', 4)])
        self.stage_id = pro_id.id

    def approve_alpha(self):
        if self.env.user.login == 'info@neiltd.com':
            return {
                'name': 'Approve Alpha',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'approve.project',
                'target': 'new',
                'view_id': self.env.ref('it-project.approve_alpha_stage').id,
                'context': {
                    'project_id': self.id,
                },
            }
        else:
            raise ValidationError('You are not allowed to approve')

    def approve_beta(self):
        if self.env.user.login == 'info@neiltd.com':
            if any(parameter.state == 'not' for parameter in self.milestone):
                raise ValidationError('All milestones must be achieved')
            else:
                return {
                    'name': 'Approve Alpha',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'approve.project',
                    'target': 'new',
                    'view_id': self.env.ref('it-project.approve_beta_stage').id,
                    'context': {
                        'project_id': self.id,
                    },
                }
        else:
            raise ValidationError('You are not allowed to approve')

    def email_client(self):
        template = self.env.ref('it-project.mail_template_IT')
        email_body = f'To {self.process_owner.name} ,<br>' \
                     f'Kindly note that {self.project_name} application developed by IT ' \
                     f'Team has been sent to you for review. <br>' \
                     f'Please review and rate the app. <br>' \
                     f'Link to the app<br>' \
                     f'{self.link}<br>' \
                     f'Click the link below for more details.' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=it.project' \
                     f'<br>Kind regards'
        template.write({'email_to': self.process_owner.work_email, 'subject': f'Project Rating',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Project Rating')

    def assign_email(self):
        template = self.env.ref('it-project.mail_template_IT')
        email_body = f'To {self.assigned_to.name} ,<br>' \
                     f'Kindly note that you have been assigned an IT project. <br>' \
                     f'Project details:<br>' \
                     f' <b>Project:- {self.project_name}</b>. <br>' \
                     f' <b>Start date:- {self.start_date}</b>. <br>' \
                     f' <b>Deadline:- {self.release_date}</b>. <br>' \
                     f'Click the link below for more details.' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=it.project' \
                     f'<br>Kind regards'
        template.write({'email_to': self.assigned_to.work_email, 'subject': f'IT Project Assigned',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'IT Project Assigned')

    def delay_notification(self):
        notes = self.search([
            ('release_date', '<=', fields.Date.today()),
            ('stages', 'in', ['assigned', 'in_progress', 'alpha', 'better'])
        ])

        for note in notes:
            note.time_stage = 'late'
            template = self.env.ref('it-project.mail_template_IT')
            email_body = f'To {note.assigned_to.name},<br>' \
                         f'Kindly note that project {note.project_name}, assigned to you is past the due date. <br>' \
                         f'The project deadline was set to be {note.release_date}<br>' \
                         f'Click the link below for more details.' \
                         f'<br>https://odoo.nationwidegroup.co.ke/web#id={note.id}&amp;' \
                         f'view_type=form&amp;model=it.project' \
                         f'<br>Kind regards'
            template.write({'email_to': note.assigned_to.work_email, 'subject': f'Project Past Due Date',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
            note.message_post(body=email_body, subject=f'Project Past Due Date')

    def trial(self):
        pass

    def rating_email(self):
        template = self.env.ref('it-project.mail_template_IT')
        email_body = f'To {self.assigned_to.name} ,<br>' \
                     f'Kindly note that your {self.project_name} app has been approved by the client. <br>' \
                     f'The app was rated {self.project_rating} stars<br>' \
                     f'Client comments: {self.client_approval}<br>' \
                     f'Click the link below for more details.' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=it.project' \
                     f'<br>Kind regards'
        template.write({'email_to': self.assigned_to.work_email, 'subject': f'IT Project Rated',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'IT Project Rated')

    def not_satisfied_email(self):
        template = self.env.ref('it-project.mail_template_IT')
        email_body = f'To {self.assigned_to.name} ,<br>' \
                     f'Kindly note that your {self.project_name} application .' \
                     f'has been declined by the client.<br>' \
                     f'Client comments: {self.client_approval}<br>' \
                     f'Click the link below for more details.' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=it.project' \
                     f'<br>Kind regards'
        template.write({'email_to': self.assigned_to.work_email,
                        'subject': f'Client Decline {self.project_name} Application',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Client Decline {self.project_name} Application')

    def not_satisfied_hod(self):
        template = self.env.ref('it-project.mail_template_IT')
        email_body = f'To {self.assigned_to.name} ,<br>' \
                     f'Kindly note that your {self.project_name} application .' \
                     f'has been declined by the HOD.<br>' \
                     f'Click the link below for more details.' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=it.project' \
                     f'<br>Kind regards'
        template.write({'email_to': self.assigned_to.work_email,
                        'subject': f'HOD Decline {self.project_name} Application',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)
        self.message_post(body=email_body, subject=f'Client Decline {self.project_name} Application')


class ProjectMilestone(models.Model):
    _name = "it.project.milestone"
    _description = 'IT Project Milestone'

    mile = fields.Char(string='Item')
    state = fields.Selection([('met', 'Achieved'), ('not', 'Not Achieved')], string='Tracking', default='not')
    met_date = fields.Datetime('Achieve Date', readonly=True)
    track_id = fields.Many2one('it.project', string="Milestones")
    status = fields.Selection(
        related='track_id.stages',
        string='Parent State',
        store=True,
        readonly=True
    )

    def update_milestone(self):
        self.state = 'met'
        self.met_date = datetime.now()


class ItProjectStages(models.Model):
    _name = 'it.project.stage'
    _description = 'IT Project  Stage'
    _order = 'sequence, id'

    name = fields.Char('Name', required=True, translate=True)
    sequence = fields.Integer('Sequence', default=20)
    fold = fields.Boolean('Folded in Maintenance Pipe')
    done = fields.Boolean('Request Done')
