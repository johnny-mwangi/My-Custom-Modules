from odoo import models, fields


# from datetime import datetime, date, timedelta
from odoo.exceptions import ValidationError


class ManpowerRequisition(models.Model):
    _name = "manpower.requisition"
    _description = "Manpower Requisition Application Model"
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = "id desc"
    _rec_name = 'request_number'

    request_number = fields.Char(string='Reference Number', readonly=True)
    requestor = fields.Many2one('hr.employee', string='Requestor')
    department = fields.Many2one('hr.department', string='Requesting Department')
    date_requested = fields.Date(string='Date Requested', default=lambda self: fields.Date.today())
    employee_type = fields.Selection([('Student Trainee', 'Student Trainee'), ('Project Hire', 'Project Hire'),
                                      ('Contract', 'Contract'), ('Regular', 'Regular')], string='Employee Type')
    number_of_vacancies = fields.Integer(string='Number Of Vacancies')
    education_requirement = fields.Text(string='Education Requirement')
    position_title = fields.Many2one('hr.job', string='Position/Title', domain="[('department_id', '=', department)]")
    date_required = fields.Date(string='Date Required')
    nature_of_request = fields.Selection([('new', 'New/Addition'), ('replacement', 'Replacement')],
                                         string='Nature Of Request')
    total_no_of_days = fields.Char(string='Total Number Of Days Required')
    age = fields.Char(string='Age Range')
    preferred_experience = fields.Text(string='Preferred Qualifications/Experience')
    brief_duties = fields.Text(string='Brief Description Of Duties')
    state = fields.Selection([('new', 'Draft'), ('p_hr', 'HR Verification'), ('recommendation', 'Management Review'),
                              ('p_md', 'Pending MD Approval'),
                              ('accepted', 'Accepted'), ('rejected', 'Rejected')], default='new', string='Status',
                             tracking=True)
    hr_comments = fields.Text(string='HR Remarks', readonly=True)
    pay_range = fields.Char(string='Gross Pay Range', readonly=True)
    md_comments = fields.Text(string='MD Remarks', readonly=True)
    hr_approval_time = fields.Datetime(string='HR Approval Time', readonly=True)
    md_approval_time = fields.Datetime(string='MD Approval Time', readonly=True)
    recommendation_comments = fields.Text(string='Review Remarks', reaonly=True)
    recommendation_time = fields.Datetime(string='Recommendation Time', reaonly=True)
    attachment = fields.Binary(string='Attachment')

    def sanity_in_who_raised(self):
        item_id = self.env.context.get('user_name')
        if item_id:
            if item_id == self.requestor.name:
                print('allowed')
            else:
                raise ValidationError('Aaah! the name selected does not match the person who logged in')
        else:
            if self.requestor.employee_role == 'supervisor':
                print('Allowed')
            else:
                raise  ValidationError('The requestor is not allowed to raise manpower requisition!!')

    def action_submit_requisition(self):
        self.sanity_in_who_raised()
        self.state = 'p_hr'
        self.request_number = self.env['ir.sequence'].next_by_code('manpower.sequence')
        template = self.env.ref('manpower_requisition.mail_template_manpower_requisition')
        if template:
            email_body = f"""
                           To HR,<br><br>
                            {self.requestor.name} of {self.department.name} department is requesting to fill 
                            the position {self.position_title.name}. The employee type will be {self.employee_type} 
                            and will be required for {self.total_no_of_days} where duties assigned will 
                            be {self.brief_duties}<br>
                            Click the link below for more information:<br>
                            <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=manpower.requisition">
                            View Request</a>
                           """
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'hr@neiltd.com, admin@neiltd.com',
                            'subject': 'Manpower Requisition Submitted',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
            return {
                'name': 'Manpower Request',
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'manpower.requisition',
                'domain': [('requestor.name', '=', self.requestor.name)],
            }

    def action_hr_approval(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'hr@neiltd.com':
            return {
                'name': 'Verify Manpower Requisition',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'manpower.requisition.wizards',
                'view_id': self.env.ref('manpower_requisition.manpower_hr_approval_form').id,
                'target': 'new',
                'context': {
                    'manpower_id': self.id,
                },
            }

    def send_for_recommendation(self):
        template = self.env.ref('manpower_requisition.mail_template_manpower_requisition')
        if template:
            email_body = f"""
                To HR,<br><br>
                {self.requestor.name} from the {self.department.name} department is requesting to fill 
                the position of {self.position_title.name}. The employee type will be {self.employee_type}, 
                and will be required for a total of {self.total_no_of_days} days. The assigned duties include: 
                {self.brief_duties}.<br>
                HR's comments: {self.hr_comments}.<br>
                Click the link below to review the request:<br>
                <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=manpower.requisition">
                View Request</a><br><br>
            """
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'project@neiltd.com, rakhi@neiltd.com',
                'subject': 'Manpower Requisition Review Request',
                'body_html': email_body
            })
            template.send_mail(self.id, force_send=True)

    def reset_to_draft(self):
        template = self.env.ref('manpower_requisition.mail_template_manpower_requisition')
        if template:
            email_body = f"""
                        To {self.requestor.name},<br><br>
                        Kindly note that your manpower request for the position of {self.position_title.name} 
                        has been sent back to you by the HR department with the following comments:
                        {self.hr_comments}.<br>
                        For more details, please click the link below:<br>
                        <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=manpower.requisition">
                        View Request</a><br><br>
                    """
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': self.requestor.work_email,
                'subject': 'Manpower Requisition Sent To Draft',
                'body_html': email_body
            })
            template.send_mail(self.id, force_send=True)

    def action_perform_recommendation(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com' or self.env.user.login == 'rakhi@neiltd.com':
            return {
                'name': 'Review Manpower Requisition',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'manpower.requisition.wizards',
                'view_id': self.env.ref('manpower_requisition.manpower_recommenders_approval_form').id,
                'target': 'new',
                'context': {
                    'manpower_id': self.id,
                },
            }

    def email_to_md(self):
        template = self.env.ref('manpower_requisition.mail_template_manpower_requisition')
        if template:
            email_body = f"""
                        To Managing Director,<br><br>
                        {self.requestor.name} from the {self.department.name} department is requesting to fill
                        the position of {self.position_title.name}. The employee type will be {self.employee_type}, 
                        and will be required for a total of {self.total_no_of_days}. The assigned duties include: 
                        {self.brief_duties}.<br>
                        HR's comments: {self.hr_comments}.<br>
                        Review Comments : {self.recommendation_comments}<br>
                        Click the link below to approve or reject the request:<br>
                        <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=manpower.requisition">
                        View Request</a><br><br>
                    """
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'niraj@neiltd.com',
                'subject': 'Manpower Requisition Approval Request',
                'body_html': email_body
            })
            template.send_mail(self.id, force_send=True)

    def send_decline_email(self):
        template = self.env.ref('manpower_requisition.mail_template_manpower_requisition')
        if template:
            email_body = f"""
                                To {self.requestor.name},<br><br>
                                Kindly note that your manpower request for the position of {self.position_title.name} 
                                has been rejected by the review team with the following comments:
                                {self.recommendation_comments}.<br>
                                For more details, please click the link below:<br>
                                <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=manpower.requisition">
                                View Request</a><br><br>
                            """
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': self.requestor.work_email,
                'email_cc': 'hr@neiltd.com, admin@neiltd.com',
                'subject': 'Manpower Requisition Rejected',
                'body_html': email_body
            })
            template.send_mail(self.id, force_send=True)

    def action_md_approval(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'topman@neiltd.com':
            return {
                'name': 'Review Manpower Requisition',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'manpower.requisition.wizards',
                'view_id': self.env.ref('manpower_requisition.manpower_md_approval_form').id,
                'target': 'new',
                'context': {
                    'manpower_id': self.id,
                },
            }

    def md_approved_the_request(self):
        template = self.env.ref('manpower_requisition.mail_template_manpower_requisition')
        if template:
            email_body = f"""
                                To Team,<br><br>
                                The manpower requisition for {self.position_title.name}  department has been approved by 
                                the Managing Director
                                Director's Comments : {self.md_comments}<br>
                                Click the link below for more details:<br>
                                <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=manpower.requisition">
                                View Request</a><br><br>
                            """
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': self.requestor.work_email,
                'email_cc': 'hr@neiltd.com, admin@neiltd.com, project@neiltd.com, rakhi@neiltd.com',
                'subject': 'Manpower Requisition Approved',
                'body_html': email_body
            })
            template.send_mail(self.id, force_send=True)

    def md_rejected_the_request(self):
        template = self.env.ref('manpower_requisition.mail_template_manpower_requisition')
        if template:
            email_body = f"""
                                        Dear Team,<br><br>
                                        The manpower requisition for {self.position_title.name}  has been rejected by 
                                        the Managing Director
                                        Director's Comments : {self.md_comments}<br>
                                        Click the link below for more details:<br>
                                        <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=manpower.requisition">
                                        View Request</a><br><br>
                                    """
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'project@neiltd.com, rakhi@neiltd.com',
                'subject': 'Manpower Requisition Rejected',
                'body_html': email_body
            })
            template.send_mail(self.id, force_send=True)

    def send_hr_an_email(self):
        template = self.env.ref('manpower_requisition.mail_template_manpower_requisition')
        if template:
            email_body = f"""
                            To HR,<br><br>
                            The manpower requisition for {self.position_title.name}  has been 
                            sent back to you by the review team.<br>
                            Review Comments : {self.recommendation_comments}<br>
                            Click the link below for more details:<br>
                            <a href="https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=manpower.requisition">
                            View Request</a><br><br>
                                            """
            template.write({
                'email_from': 'info@neiltd.com',
                'email_to': 'project@neiltd.com, rakhi@neiltd.com',
                'subject': 'Manpower Requisition Sent Back To HR',
                'body_html': email_body
            })
            template.send_mail(self.id, force_send=True)


class ManpowerFieldInterview(models.Model):
    _inherit = 'hr.applicant'

    manpower_reference = fields.Many2one('manpower.requisition', string='Manpower Requisition',
                                         domain="[('state', '=', 'accepted'), "
                                                "('position_title', '=', job_id)]")

