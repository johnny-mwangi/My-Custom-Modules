import logging
from odoo import api, fields, models
from datetime import datetime, date, timedelta

from odoo.exceptions import ValidationError


class CustomerComplaint(models.Model):
    _name = 'customer.complaint'
    _description = 'Customer Complaint'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    complaint_number = fields.Char(string='Complaint No.', readonly=True, copy=False)
    client_name = fields.Char(string='Client Name')
    client_email = fields.Char(string='Client Email')
    client_address = fields.Char(string='Client Address')
    contact_person = fields.Char(string='Contact Person')
    phone_contact = fields.Char(string='Phone contact')
    complaint_category = fields.Selection([
        ('product', 'Product'),
        ('service', 'Service')
    ], string='Complaint Category')
    details = fields.Text(string='Complaint Details')
    details_pro = fields.Text(string='Complaint Details', readonly=True)
    invoice_no = fields.Char(string='Invoice No.')
    sales_person = fields.Char(string='Sales Person')
    date_raised = fields.Date(string='Raised Date')
    assigned_by = fields.Many2one('res.users', string='Assigned By')
    assigned_on = fields.Date(string='Assigned On')
    deadline_assign = fields.Date(string='Assignment Deadline')
    deadline_complaint = fields.Date(string='Complaint Close Deadline')
    assign_remarks = fields.Char(string='Assignment Remarks')
    date_completed = fields.Date(string='Completion Date')
    assigned_to = fields.Many2one('hr.employee', string='Assigned To')
    root_cause = fields.Text(string='Root Cause')
    correction = fields.Text(string='Correction')
    corrective_action = fields.Text(string='Corrective Action')
    verified_by = fields.Many2one('hr.employee', string='Verified By')
    verification_deadline = fields.Date(string='Verification Deadline')
    verification_remarks = fields.Text(string='Verification Remarks')
    verified_on = fields.Date(string='Verification On')
    product = fields.Many2one('product.template', string='Product')
    product_category = fields.Many2one('product.category', string='Product Category')
    status = fields.Selection([
        ('assignment_pending', 'Pending Assignment'),
        ('assigned', 'Assigned'),
        ('correction', 'Correction'),
        ('corrective_action', 'Corrective Action'),
        ('pending_verification', 'Verification'),
        ('closed', 'Closed'),
        ('terminated', 'Terminated'),
    ], string='Status', default='assignment_pending', tracking=True)
    question_id = fields.Many2one('survey.user_input', string='Survey Ids')

    @api.model
    def create(self, vals):
        # Call the super method to create the record
        record = super(CustomerComplaint, self).create(vals)

        # Generate the complaint number using the sequence
        if not record.complaint_number:
            seq_code = 'customer.complaint.number'
            sequence = self.env['ir.sequence'].next_by_code(seq_code)
            record.write({'complaint_number': sequence})

        return record

    def name_get(self):
        result = []
        for record in self:
            name = record.complaint_number or record.id
            result.append((record.id, name))
        return result

    @api.model
    def _cron_check_overdue_assignments(self):
        # Get today's date
        today = date.today()

        # Search for complaints where the deadline_assign is in the past and the status is still 'assignment_pending'
        overdue_complaints = self.search([
            ('status', '=', 'assignment_pending'),
            ('deadline_assign', '<', today)
        ])

        # HR Email for escalation
        hr_email = 'hr@neiltd.com'

        # Loop through overdue complaints and send escalation emails
        for complaint in overdue_complaints:
            # Prepare the email template (you can customize the template as needed)
            template = self.env.ref('customer_complaint.mail_template_escalation_complaint')

            if hr_email:
                email_values = {
                    'email_to': hr_email,
                    'subject': f"Escalation: Customer Complaint {complaint.complaint_number} Not Assigned",
                    'body_html': f"""
                                  <p>Dear HR,</p>
                                  <p>The following customer complaint has not been assigned and is past the assignment deadline:</p>
                                  <ul>
                                      <li><strong>Complaint ID:</strong> {complaint.complaint_number}</li>
                                      <li><strong>Client Name:</strong> {complaint.client_name}</li>
                                      <li><strong>Details:</strong> {complaint.details}</li>
                                      <li><strong>Assigned By:</strong> {complaint.assigned_by.name if complaint.assigned_by else 'N/A'}</li>
                                      <li><strong>Deadline for Assignment:</strong> {complaint.deadline_assign}</li>
                                  </ul>
                                  <p>Please take the necessary action.</p>
                                  <p>Best regards,</p>
                                  <p>Complaint Management System</p>
                              """
                }

                # Send the email
                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': email_values['email_to'],
                    'subject': email_values['subject'],
                    'body_html': email_values['body_html'],
                })
                template.send_mail(complaint.id, force_send=True)

            # Log the escalation in the chatter
            complaint.message_post()

    @api.model
    def _cron_check_overdue_complaints(self):
        # Get today's date
        today = date.today()

        # Search for complaints where the deadline_complaint is in the past
        # and the status is either 'assigned', 'correction', or 'corrective_action'
        overdue_complaints = self.search([
            ('status', 'in', ['assigned', 'correction', 'corrective_action']),
            ('deadline_complaint', '<', today)
        ])

        # HR Email for escalation
        hr_email = 'hr@neiltd.com'

        # Loop through overdue complaints and send escalation emails
        for complaint in overdue_complaints:
            # Prepare the email template (you can customize the template as needed)
            template = self.env.ref('customer_complaint.mail_template_escalation_complaint')

            if hr_email:
                email_values = {
                    'email_to': hr_email,
                    'subject': f"Escalation: Customer Complaint {complaint.id} Not Closed",
                    'body_html': f"""
                                   <p>Dear HR,</p>
                                   <p>The following customer complaint has not been closed and is past the complaint deadline:</p>
                                   <ul>
                                       <li><strong>Complaint ID:</strong> {complaint.complaint_number}</li>
                                       <li><strong>Client Name:</strong> {complaint.client_name}</li>
                                       <li><strong>Details:</strong> {complaint.details}</li>
                                       <li><strong>Status:</strong> {complaint.status}</li>
                                       <li><strong>Assigned By:</strong> {complaint.assigned_by.name if complaint.assigned_by else 'N/A'}</li>
                                       <li><strong>Deadline for Complaint Resolution:</strong> {complaint.deadline_complaint}</li>
                                   </ul>
                                   <p>Please take the necessary action to close the complaint.</p>
                                   <p>Best regards,</p>
                                   <p>Complaint Management System</p>
                               """
                }

                # Send the email
                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': email_values['email_to'],
                    'subject': email_values['subject'],
                    'body_html': email_values['body_html'],
                })
                template.send_mail(complaint.id, force_send=True)

            # Log the escalation in the chatter
            complaint.message_post(body="Escalation email sent to HR regarding overdue complaint.")

    def action_open_assign_wizard(self):
        return {
            'name': 'Assign Complaint',
            'type': 'ir.actions.act_window',
            'res_model': 'assign.complaint.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_assigned_to': self.assigned_to.id,
                        'default_assign_remarks': self.assign_remarks},
        }

    def action_open_root_cause_wizard(self):
        return {
            'name': 'Root Cause',
            'type': 'ir.actions.act_window',
            'res_model': 'root.cause.complaint.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'root_cause': self.root_cause},
        }

    def action_open_correction_wizard(self):
        return {
            'name': 'Correction',
            'type': 'ir.actions.act_window',
            'res_model': 'correction.complaint.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'correction': self.correction},
        }

    def action_open_corrective_action_wizard(self):
        return {
            'name': 'Corrective Action',
            'type': 'ir.actions.act_window',
            'res_model': 'corrective.action.complaint.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'corrective_action': self.corrective_action},
        }

    def action_open_verification_wizard(self):
        return {
            'name': 'Verification',
            'type': 'ir.actions.act_window',
            'res_model': 'verification.complaint.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_assigned_to': self.assigned_to.id,
                        'default_assign_remarks': self.assign_remarks},
        }


class AssignComplaintWizard(models.TransientModel):
    _name = 'assign.complaint.wizard'
    _description = 'Assign Complaint Wizard'

    assigned_to = fields.Many2one('hr.employee', string='Assigned To', required=True)
    assign_remarks = fields.Char(string='Assignment Remarks')

    # assigned_by = fields.Many2one('res.users', string='Assigned By', default=lambda self: self.env.user)

    def action_assign_complaint(self):
        # Check if the user is allowed to assign
        allowed_users = ['qc@neiltd.com', 'rakhi@neiltd.com', 'info@neiltd.com']
        if self.env.user.login not in allowed_users:
            raise ValidationError("You are not allowed to assign complaints.")

        # Get the active complaint record
        complaint_id = self.env.context.get('active_id')
        complaint = self.env['customer.complaint'].browse(complaint_id)

        # Generate and assign the complaint number if not already set
        if not complaint.complaint_number:
            seq_code = 'customer.complaint.number'
            complaint_number = self.env['ir.sequence'].next_by_code(seq_code)
            complaint.write({'complaint_number': complaint_number})

        # Update the complaint with assigned_to and assign_remarks
        complaint.write({
            'assigned_to': self.assigned_to.id,
            'assigned_by': self.env.user.id,
            'assign_remarks': self.assign_remarks,
            'assigned_on': fields.Datetime.now(),
            'deadline_complaint': fields.Datetime.now() + timedelta(days=2),
            'status': 'assigned',  # Move to the next status
        })

        # Prepare and send the email
        if self.assigned_to.work_email:
            template = self.env.ref('customer_complaint.mail_template_customer_complaint')
            email_values = {
                'email_to': self.assigned_to.work_email,
                'subject': 'New Customer Complaint Assigned to You',
                'body_html': f"""
                       <p>Dear {self.assigned_to.name},</p>
                       <p>You have been assigned a new customer complaint.</p>
                       <p><strong>Complaint Details:</strong></p>
                       <ul>
                           <li><strong>Complaint ID:</strong> {complaint.complaint_number}</li>
                           <li><strong>Assigned By:</strong> {self.env.user.name}</li>
                           <li><strong>Assignment Remarks:</strong> {self.assign_remarks or 'N/A'}</li>
                           <li><strong>Deadline:</strong> {complaint.deadline_complaint.strftime('%Y-%m-%d')}</li>
                       </ul>
                       <p>
                        https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=customer.complaint
                        </p>
                       <p>Please review and address the complaint promptly.</p>
                       <p>Best regards,</p>
                       <p>The Complaints Management Team</p>
                   """,
            }
            template.write({'email_to': email_values['email_to'], 'subject': email_values['subject'],
                            'body_html': email_values['body_html']})
            template.send_mail(complaint_id, force_send=True)

            # Log the email in the chatter
            complaint.message_post()


class RootCauseComplaintWizard(models.TransientModel):
    _name = 'root.cause.complaint.wizard'
    _description = 'Root Cause Complaint Wizard'

    root_cause = fields.Text(string='Root Cause', required=True)
    product = fields.Many2one('product.template', string='Product', required=True)
    product_category = fields.Many2one('product.category', string='Product Category')
    done_by = fields.Many2one('hr.employee', string='Done By', required=True)
    pin = fields.Char(string='ID Number', required=True)

    @api.model
    def default_get(self, fields):
        res = super(RootCauseComplaintWizard, self).default_get(fields)
        # Get the active complaint record
        complaint_id = self.env.context.get('active_id')
        complaint = self.env['customer.complaint'].browse(complaint_id)
        if complaint and 'done_by' in fields:
            res['done_by'] = complaint.assigned_to.id  # Default to the assigned_to person
        return res

    @api.onchange('product')
    def _onchange_product(self):
        if self.product:
            # Automatically set the product_category based on the selected product
            self.product_category = self.product.categ_id

    def action_root_cause_complaint(self):
        # Get the active complaint record
        complaint_id = self.env.context.get('active_id')
        complaint = self.env['customer.complaint'].browse(complaint_id)
        # Validate the PIN
        if self.done_by and self.pin != self.done_by.identification_id:
            raise ValidationError("You are not authorized to fill in root cause.")

        # Update the complaint with assigned_to and assign_remarks
        complaint.write({
            'root_cause': self.root_cause,
            'product': self.product.id,
            'product_category': self.product.categ_id,
            'status': 'correction',  # Move to the next status
        })


class CorrectionComplaintWizard(models.TransientModel):
    _name = 'correction.complaint.wizard'
    _description = 'Correction Complaint Wizard'

    correction = fields.Text(string='Correction', required=True)
    done_by = fields.Many2one('hr.employee', string='Done By', required=True)
    pin = fields.Char(string='ID Number', required=True)

    @api.model
    def default_get(self, fields):
        res = super(CorrectionComplaintWizard, self).default_get(fields)
        # Get the active complaint record
        complaint_id = self.env.context.get('active_id')
        complaint = self.env['customer.complaint'].browse(complaint_id)
        if complaint and 'done_by' in fields:
            res['done_by'] = complaint.assigned_to.id  # Default to the assigned_to person
        return res

    def action_correction_complaint(self):
        # Get the active complaint record
        complaint_id = self.env.context.get('active_id')
        complaint = self.env['customer.complaint'].browse(complaint_id)

        # Validate the PIN
        if self.done_by and self.pin != self.done_by.identification_id:
            raise ValidationError("You are not authorized to fill in the correction.")

        # Update the complaint with assigned_to and assign_remarks
        complaint.write({
            'correction': self.correction,
            'status': 'corrective_action',  # Move to the next status
        })


class CorrectiveActionComplaintWizard(models.TransientModel):
    _name = 'corrective.action.complaint.wizard'
    _description = 'Corrective Action Complaint Wizard'

    corrective_action = fields.Text(string='Corrective Action', required=True)
    done_by = fields.Many2one('hr.employee', string='Done By', required=True)
    pin = fields.Char(string='ID Number', required=True)

    @api.model
    def default_get(self, fields):
        res = super(CorrectiveActionComplaintWizard, self).default_get(fields)
        # Get the active complaint record
        complaint_id = self.env.context.get('active_id')
        complaint = self.env['customer.complaint'].browse(complaint_id)
        if complaint and 'done_by' in fields:
            res['done_by'] = complaint.assigned_to.id  # Default to the assigned_to person
        return res

    def action_corrective_action_complaint(self):
        # Get the active complaint record
        complaint_id = self.env.context.get('active_id')
        complaint = self.env['customer.complaint'].browse(complaint_id)
        if self.done_by and self.pin != self.done_by.identification_id:
            raise ValidationError("You are not authorized to fill in the corrective action.")

        # Update the complaint with assigned_to and assign_remarks
        complaint.write({
            'corrective_action': self.corrective_action,
            'date_completed': fields.Datetime.now(),
            'verification_deadline': fields.Datetime.now() + timedelta(days=14),
            'status': 'pending_verification',  # Move to the next status
        })

        # Prepare and send the email
        email_to = 'ims@neiltd.com'
        if email_to:
            template = self.env.ref('customer_complaint.mail_template_customer_complaint')
            email_values = {
                'email_to': email_to,
                'subject': 'Customer Complaint Corrective Action Completed',
                'body_html': f"""
                          <p>Dear IMS Team,</p>
                          <p>The following customer complaint has been completed:</p>
                          <p><strong>Complaint Details:</strong></p>
                          <ul>
                              <li><strong>Complaint ID:</strong> {complaint.complaint_number}</li>
                              <li><strong>Corrective Action:</strong> {self.corrective_action}</li>
                              <li><strong>Root Cause:</strong> {complaint.root_cause or 'N/A'}</li>
                              <li><strong>Correction:</strong> {complaint.correction or 'N/A'}</li>
                              <li><strong>Verification Deadline:</strong> {complaint.verification_deadline.strftime('%Y-%m-%d')}</li>
                          </ul>
                          <p>Please review the corrective action and verify it before the deadline.</p>
                          <p>Best regards,</p>
                          <p>The Complaints Management Team</p>
                      """,
            }
            template.write({'email_to': email_values['email_to'], 'subject': email_values['subject'],
                            'body_html': email_values['body_html']})
            template.send_mail(complaint_id, force_send=True)

        # Log the completion and email in the chatter
        complaint.message_post()


class VerificationComplaintWizard(models.TransientModel):
    _name = 'verification.complaint.wizard'
    _description = 'Verification Complaint Wizard'

    verification_remarks = fields.Text(string='Verification Remarks', required=True)
    verified_by = fields.Many2one('hr.employee', string='Verified By', required=True,
                                  domain="[('department_id.name', '=', 'HR, ADMIN & QHSE')]")
    pin = fields.Char(string='ID Number', required=True)

    def action_verification_complaint(self):
        # Get the active complaint record
        complaint_id = self.env.context.get('active_id')
        complaint = self.env['customer.complaint'].browse(complaint_id)

        if self.verified_by and self.pin != self.verified_by.identification_id:
            raise ValidationError("The ID number does not match the identification ID of the employee.")

        # Update the complaint with assigned_to and assign_remarks
        complaint.write({
            'verification_remarks': self.verification_remarks,
            'verified_on': fields.Datetime.now(),
            'status': 'closed',  # Move to the next status
            'verified_by': self.verified_by.id,  # Move to the next status
        })

        # Prepare and send the email
        email_to = complaint.assigned_by.login  # Assigned by user's email
        cc_email = 'rakhi@neiltd.com'

        if email_to:
            template = self.env.ref('customer_complaint.mail_template_customer_complaint')
            email_values = {
                'email_to': email_to,
                'email_cc': cc_email,
                'subject': 'Customer Complaint Verification Completed',
                'body_html': f"""
                    <p>Dear {complaint.assigned_by.name},</p>
                    <p>The verification for the following customer complaint has been completed:</p>
                    <p><strong>Complaint Details:</strong></p>
                    <ul>
                        <li><strong>Complaint ID:</strong> {complaint.complaint_number}</li>
                         <li><strong>Client Name:</strong> {complaint.client_name}</li>
                        <li><strong>Complaint Details:</strong> {complaint.details}</li>
                        <li><strong>Assigned To:</strong> {complaint.assigned_to.name}</li>
                        <li><strong>Assigned By:</strong> {complaint.assigned_by.name}</li>
                        <li><strong>Complaint Created On:</strong> {complaint.date_raised}</li>
                        <li><strong>Complaint Deadline:</strong> {complaint.deadline_complaint}</li>
                        <li><strong>Root Cause:</strong> {complaint.root_cause or 'N/A'}</li>
                        <li><strong>Correction:</strong> {complaint.correction or 'N/A'}</li>
                        <li><strong>Corrective Action:</strong> {complaint.corrective_action}</li>
                        <li><strong>Verification Remarks:</strong> {self.verification_remarks}</li>
                        <li><strong>Verified On:</strong> {fields.Datetime.now()}</li>
                        <li><strong>Verified By:</strong> {self.verified_by.name}</li>
                    </ul>
                    <p>Best regards,</p>
                    <p>The Complaints Management Team</p>
                """,
            }
            template.write({
                'email_to': email_values['email_to'],
                'email_cc': email_values['email_cc'],
                'subject': email_values['subject'],
                'body_html': email_values['body_html'],
            })
            template.send_mail(complaint.id, force_send=True)

        # Log the verification and email in the chatter
        complaint.message_post()

    def action_terminate_complaint(self):
        complaint_id = self.env.context.get('active_id')
        complaint = self.env['customer.complaint'].browse(complaint_id)
        complaint.status = 'terminated'

    def action_verification_complaint_reject(self):
        # Get the active complaint record
        complaint_id = self.env.context.get('active_id')
        complaint = self.env['customer.complaint'].browse(complaint_id)

        if self.verified_by and self.pin != self.verified_by.identification_id:
            raise ValidationError("The ID number does not match the identification ID of the employee.")

        # Update the complaint with assigned_to and assign_remarks
        complaint.write({
            'verification_remarks': self.verification_remarks,
            'verified_on': fields.Datetime.now(),
            'status': 'assigned',  # Move to the next status
            'verified_by': self.verified_by.id,  # Move to the next status
        })

        # Prepare and send the rejection email
        email_to = complaint.assigned_to.work_email

        if email_to:
            template = self.env.ref('customer_complaint.mail_template_customer_complaint')
            email_values = {
                'email_to': email_to,
                'subject': 'Corrective Action Rejected',
                'body_html': f"""
                        <p>Dear {complaint.assigned_to.name},</p>
                        <p>Your corrective action for the following customer complaint has been rejected:</p>
                        <p><strong>Complaint Details:</strong></p>
                        <ul>
                            <li><strong>Complaint ID:</strong> {complaint.complaint_number}</li>
                            <li><strong>Client Name:</strong> {complaint.client_name}</li>
                            <li><strong>Complaint Details:</strong> {complaint.details}</li>
                            <li><strong>Assigned By:</strong> {complaint.assigned_by.name}</li>
                            <li><strong>Corrective Action:</strong> {complaint.corrective_action}</li>
                            <li><strong>Verification Remarks:</strong> {self.verification_remarks}</li>
                            <li><strong>Verification Rejected On:</strong> {fields.Datetime.now()}</li>
                            <li><strong>Verified By:</strong> {self.verified_by.name}</li>
                    
                        </ul>
                        <p>
                        https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=customer.complaint
                        </p>
                        <p>Please review the root cause, corrective action and address the verification remarks.</p>
                        <p>Best regards,</p>
                        <p>The Complaints Management Team</p>
                    """,
            }
            template.write({
                'email_to': email_values['email_to'],
                'subject': email_values['subject'],
                'body_html': email_values['body_html'],
            })
            template.send_mail(complaint.id, force_send=True)

        # Log the rejection and email in the chatter
        complaint.message_post()
