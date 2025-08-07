import logging
from datetime import timedelta

from odoo import models, fields

_logger = logging.getLogger(__name__)


class SurveyToCustomerComplaint(models.Model):
    _inherit = 'survey.user_input'

    def call_the_action_here(self):
        # ----------------- Check if it is a costomer complaint ----------------------------
        if self.survey_id.title == 'Customer Complaint Survey':
            # -------- Check If the Record Is Created ------------------------------------------
            created = self.env['customer.complaint'].search([('question_id', '=', self.id)])
            if not created:
                # ----------------------------- Gathering survey information -----------------------------------------------------
                name = self.env['survey.user_input.line'].search([('question_id.title', '=', 'Client Name'),
                                                                  ('user_input_id', '=', self.id)])
                email = self.env['survey.user_input.line'].search([('question_id.title', '=', 'Client Email'),
                                                                   ('user_input_id', '=', self.id)])

                address = self.env['survey.user_input.line'].search([('question_id.title', '=', 'Client Address'),
                                                                     ('user_input_id', '=', self.id)])
                contact_person = self.env['survey.user_input.line'].search([('question_id.title', '=', 'Contact Person'),
                                                                            ('user_input_id', '=', self.id)])
                phone_contact = self.env['survey.user_input.line'].search([('question_id.title', '=', 'Phone Contact'),
                                                                           ('user_input_id', '=', self.id)])
                category = self.env['survey.user_input.line'].search(
                    [('question_id.title', '=', 'Complaint/Concern category'),
                     ('user_input_id', '=', self.id)])
                details = self.env['survey.user_input.line'].search([('question_id.title', '=', 'Details'),
                                                                     ('user_input_id', '=', self.id)])
                invoice_number = self.env['survey.user_input.line'].search([('question_id.title', '=', 'Invoice No.'),
                                                                            ('user_input_id', '=', self.id)])
                sales_person = self.env['survey.user_input.line'].search([('question_id.title', '=', 'Sales Person'),
                                                                          ('user_input_id', '=', self.id)])

                # ----------------------------------------Creating the record ---------------------------------------------
                item = self.env['customer.complaint'].create({
                    'client_name': name.display_name,
                    'client_email': email.display_name,
                    'client_address': address.display_name,
                    'contact_person': contact_person.display_name,
                    'phone_contact': phone_contact.display_name,
                    'complaint_category': category.display_name,
                    'details': details.value_text_box,
                    'invoice_no': invoice_number.display_name,
                    'sales_person': sales_person.display_name,
                    'question_id': self.id,
                    'date_raised': fields.Date.context_today(self),
                    'deadline_assign': fields.Date.context_today(self) + timedelta(days=2),
                })
                template = self.env.ref('customer_complaint.mail_template_complaint_notification')
                email_body = f'To IMS,<br>' \
                             f'Kindly note that a customer complaint has been raised: <br>' \
                             f'Client Name: {name.display_name}.<br>' \
                             f'Contact Person: {contact_person.display_name}.<br>' \
                             f'Complaint Category: {category.display_name}.<br>' \
                             f'Complaint Details: {details.display_name}<br> ' \
                             f'Assignment Deadline: {item.deadline_assign} <br>' \
                             f'Click the link below to assign the complaint.<br>' \
                             f'https://odoo.neiltd.com/web#id={item.id}&amp;' \
                             f'view_type=form&amp;model=customer.complaint'
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': 'rakhi@neiltd.com',
                                'email_cc': 'ims@neiltd.com',
                                'subject': f'Customer Complaint Submitted',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
            else:
                print('The complaint has already been raised')
        elif self.survey_id.title == 'Exit Interview Form':
            name = self.env['survey.user_input.line'].search([('question_id.title', '=', 'Name'),
                                                              ('user_input_id', '=', self.id)])
            template = self.env.ref('customer_complaint.mail_template_complaint_notification')
            email_body = f'To HR,<br>' \
                         f'Kindly note that {name.display_name} has submitted exit interview report <br>' \
                         f'Click the link below for more information.<br>' \
                         f'https://odoo.neiltd.com/web#id={self.id}&amp;' \
                         f'view_type=form&amp;model=survey.user_input'
            template.write({'email_from': 'info@neiltd.com',
                            'email_to': 'hr@neiltd.com,admin@neiltd.com',
                            'subject': f'Exit Interview',
                            'body_html': email_body})
            template.send_mail(self.id, force_send=True)
    # def action_create_customer_complaint(self):
    #     for record in self:
    #         # Define the question IDs for each field
    #         question_ids = {
    #             'client_name': self.env.ref('customer_complaint.customer_complaint_survey_question_1').id,
    #             'client_email': self.env.ref('customer_complaint.customer_complaint_survey_question_2').id,
    #             'client_address': self.env.ref('customer_complaint.customer_complaint_survey_question_3').id,
    #             'contact_person': self.env.ref('customer_complaint.customer_complaint_survey_question_4').id,
    #             'phone_contact': self.env.ref('customer_complaint.customer_complaint_survey_question_5').id,
    #             'complaint_category': self.env.ref('customer_complaint.customer_complaint_survey_question_6').id,
    #             'details': self.env.ref('customer_complaint.customer_complaint_survey_question_7').id,
    #             'invoice_no': self.env.ref('customer_complaint.customer_complaint_survey_question_8').id,
    #             'sales_person': self.env.ref('customer_complaint.customer_complaint_survey_question_9').id,
    #         }
    #
    #         # Search for the answers to each question
    #         answers = {field: self.env['survey.user_input.line'].search([
    #             ('user_input_id', '=', record.id),
    #             ('question_id', '=', question_id)
    #         ]) for field, question_id in question_ids.items()}
    #
    #         # Extract values from the answers
    #         answer_values = {
    #             'client_name': answers['client_name'].mapped('value_char_box'),
    #             'client_email': answers['client_email'].mapped('value_char_box'),
    #             'client_address': answers['client_address'].mapped('value_char_box'),
    #             'contact_person': answers['contact_person'].mapped('value_char_box'),
    #             'phone_contact': answers['phone_contact'].mapped('value_char_box'),
    #             'complaint_category': answers['complaint_category'].mapped('value_char_box'),
    #             # Should match the selection value
    #             'details': answers['details'].mapped('value_text_box'),  # For text box
    #             'invoice_no': answers['invoice_no'].mapped('value_char_box'),
    #             'sales_person': answers['sales_person'].mapped('value_char_box'),
    #         }
    #
    #         # Print the value of the complaint_category field
    #         print("Complaint Category:", answer_values['complaint_category'])
    #
    #         # Create the customer complaint record
    #         self.env['customer.complaint'].create({
    #             'client_name': answer_values['client_name'][0] if answer_values['client_name'] else False,
    #             'client_email': answer_values['client_email'][0] if answer_values['client_email'] else False,
    #             'client_address': answer_values['client_address'][0] if answer_values['client_address'] else False,
    #             'contact_person': answer_values['contact_person'][0] if answer_values['contact_person'] else False,
    #             'phone_contact': answer_values['phone_contact'][0] if answer_values['phone_contact'] else False,
    #             'complaint_category': answer_values['complaint_category'][0] if answer_values[
    #                 'complaint_category'] else False,
    #             'details': answer_values['details'][0] if answer_values['details'] else False,
    #             'invoice_no': answer_values['invoice_no'][0] if answer_values['invoice_no'] else False,
    #             'sales_person': answer_values['sales_person'][0] if answer_values['sales_person'] else False,
    #             'date_raised': fields.Date.context_today(self),
    #             'deadline_assign': fields.Date.context_today(self) + timedelta(days=2),
    #             # Set deadline to 2 days from today
    #         })
    #
    #         _logger.info(
    #             f'Customer complaint created for {answer_values["client_name"][0] if answer_values["client_name"] else "Unknown"}')
