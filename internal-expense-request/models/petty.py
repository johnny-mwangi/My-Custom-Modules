from odoo.exceptions import ValidationError
from datetime import datetime

from odoo import api, fields, models, http


def send_email(dat, to, body, subject):
    template = dat.env.ref('internal-expense-request.mail_template_hr')
    mail_to = ', '.join(to)
    template.write({'email_to': mail_to,
                    'subject': subject,
                    'body_html': body})

    template.send_mail(dat.id, force_send=True)


class FinanceRestriction(models.Model):
    _inherit = ['hr.expense']
    submit_id = fields.Char("Submit_id")


class PettyCash(models.Model):
    _name = "petty.cash"
    _description = 'Petty Cash Request Records'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Text(string="Description", required=True)
    head_dep = fields.Many2one('res.users', string="To Approve", required=True)
    product_id = fields.Many2one('product.product', string="Expense", required=True,
                                 domain="[('can_be_expensed', '=', True)]")
    unit_amount = fields.Float(string="Unit price")
    quantity = fields.Float(string="Quantity")
    employee_id = fields.Many2one('hr.employee', string="Employee", required=True)
    req_date = fields.Date(string="Request Date", required=False, default=lambda self: fields.Date.today())
    accompanied = fields.Many2many('hr.employee', tracking=True, string='Employee(s) To Travel')

    transport = fields.Selection([('air', 'Air'), ('lan', 'Land')], string='Transport', readonly=True)
    transport_cost = fields.Float('Transport Cost(Ksh)', readonly=True)
    meals = fields.Float('Meals Cost', readonly=True)
    accommodation = fields.Float('Accommodation', readonly=True)
    any_other = fields.Char('Any Other Cost (Description)')
    others = fields.Float('Cost For Any Other', readonly=True)
    total = fields.Float('Total Budget Cost', readonly=True)
    log_user = fields.Many2one('res.users', string='Logged In User', default=lambda self: self.env.user)

    # additional Fields
    pay_transport = fields.Selection([('client', 'Client'), ('company', 'Company')],
                                     string='Cost Paid By', readonly=True)
    pay_meals = fields.Selection([('client', 'Client'), ('company', 'Company'), ('n/a', 'Not Applicable')],
                                 string='Cost Paid By', readonly=True)
    pay_accommodation = fields.Selection([('client', 'Client'), ('company', 'Company'), ('n/a', 'Not Applicable')],
                                         string='Cost Paid By', readonly=True)
    urgency = fields.Selection([('urgent', 'Urgent'), ('not_urgent', 'Not Urgent'), ('normal', 'Normal')],
                               string='Urgency', readonly=True)
    luggage = fields.Selection([('large', 'Large'), ('medium', 'Medium'), ('small', 'Small'), ('none', 'None')],
                               string='Luggage Size', readonly=True)
    tool_value = fields.Selection([('low', 'Low'), ('medium', 'Medium'), ('high', 'High')], string='Luggage Value',
                                  readonly=True)

    state = fields.Selection([
        ('new', 'New'),
        ('hod', 'pending HOD approval'),
        ('hr', 'Pending HR approval'),
        ('top', 'Pending Finance approval'),
        ('finance', 'Approved'),
        ('refused', 'Rejected')

    ], string='Status', copy=False, index=True, readonly=True, store=True, default='new',
        help="Status of the expense.", tracking=True)

    # travel request fields
    head = fields.Many2one('hr.employee')
    pname = fields.Char("Product Name", related='product_id.name')
    destination = fields.Char("Destination", tracking=True)
    departure_date = fields.Date("Departure Date", tracking=True)
    purpose = fields.Text("Purpose Of Travel", tracking=True)
    return_date = fields.Date("Return Date", tracking=True)
    user_field = fields.Many2one('res.users', tracking=True, string='User Field', default=lambda self: self.env.user,
                                 readonly=True)
    def_quantity = fields.Float('trial', default='1.0')

    # Approval Comments Fields
    hod_comment = fields.Char(string='HOD Comments', tracking=True)
    hr_comment = fields.Char(string='HR Comments', tracking=True)
    md_comment = fields.Char(string='Finance Comments', tracking=True)
    hod_date = fields.Date("HOD approval date")
    hr_date = fields.Date("HR approval date")
    md_date = fields.Date("Finance approval date")

    def create_hr_expense(self):
        if self.pname == 'Travel':
            # Create a new hr.expense record based on the current petty.cash record
            for petty_cash in self.filtered(lambda pc: pc.state == 'finance'):
                hr_expense_vals = {
                    'name': petty_cash.name,
                    'total_amount_currency': petty_cash.total,
                    'quantity': petty_cash.def_quantity,
                    'employee_id': petty_cash.employee_id.id,
                    'product_id': petty_cash.product_id.id,
                    'submit_id': self.id,
                    # Add other fields as needed
                }
                self.env['hr.expense'].create(hr_expense_vals)

        elif self.pname != 'Travel':
            # Create a new hr.expense record based on the current petty.cash record
            for petty_cash in self.filtered(lambda pc: pc.state == 'finance'):
                hr_expense_vals = {
                    'name': petty_cash.name,
                    'total_amount_currency': petty_cash.unit_amount,
                    'quantity': 1,
                    'employee_id': petty_cash.employee_id.id,
                    'product_id': petty_cash.product_id.id,
                    'submit_id': self.id,
                    # Add other fields as needed
                }
                self.env['hr.expense'].create(hr_expense_vals)

    # Hod approval Wizad

    def hod_approval(self):
        if self.env.user.login == "info@neiltd.com" or self.env.user.id == self.head_dep.id:
            if self.pname == 'Travel':
                test_view = self.env.ref('internal-expense-request.hod_approval_comments')
                return {
                    'type': 'ir.actions.act_window',
                    'name': 'HOD Comments',
                    'res_model': 'approval.comment',
                    'view_mode': 'form',
                    'target': 'new',
                    'view_id': test_view.id,
                    'context': {
                        'Petty_id': self.id,
                    },
                }
            else:
                test_view = self.env.ref('internal-expense-request.hod_prtty_cash')
                return {
                    'type': 'ir.actions.act_window',
                    'name': 'HOD Comments',
                    'res_model': 'approval.comment',
                    'view_mode': 'form',
                    'target': 'new',
                    'view_id': test_view.id,
                    'context': {
                        'Petty_id': self.id,
                    },
                }
        else:
            raise ValidationError('Only the selected HOD can approve this request.')

    def send_completed_email(self):
        template = self.env.ref('internal-expense-request.mail_template_hr')

        for petty_cash in self:
            if petty_cash.head_dep and petty_cash.head_dep.login:
                recipient_email = petty_cash.head_dep.login
                accompanied_employees = [employee.name for employee in self.accompanied]
                email_body = f'To {self.head_dep.name},<br>Kindly note that a Travel request has been raised by ' \
                             f'{self.employee_id.name}<br>with the following details<br><br> Employee to Travel: ' \
                             f'{", ".join(accompanied_employees)}<br>Departure date:   {self.departure_date}<br>Return date : ' \
                             f'{self.return_date}<br>Destination/Site:  {self.destination}<br>Purpose of Travel: ' \
                             f'{self.purpose}<br><br>Please click the link below to Approve or Reject the request ' \
                             f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=petty.cash <br>' \
                             f'Kind regards<br> {self.employee_id.name}'

                # Update the template's email fields
                template.write({'email_to': recipient_email, 'subject': f'Travel Request Raised- {self.id}',
                                'body_html': email_body})

                # Send the email
                template.send_mail(petty_cash.id, force_send=True)

                # Create a message in the chatter
                self.message_post(body=email_body, subject=f'Travel Request Raised- {self.id}')

    def send_completed_email2(self):
        template = self.env.ref('internal-expense-request.mail_template_hr')

        for petty_cash in self:
            if petty_cash.head_dep and petty_cash.head_dep.login:
                recipient_email = petty_cash.head_dep.login
                accompanied_employees = [employee.name for employee in self.accompanied]
                # template.write({'email_to': recipient_email,
                #                 'subject': f'Petty Cash Request Raised - {self.id}',
                email_body = f'To {self.head_dep.name},<br>' \
                             f'Kindly note that a Petty Cash request has been raised by ' \
                             f'{self.employee_id.name}<br>' \
                             f'with the following details<br><br> ' \
                             f'Expense: {self.product_id.name}<br>' \
                             f'Description : {self.name}<br>' \
                             f'Unit Price:{self.unit_amount}<br>' \
                             f'Quantity: {self.quantity}<br><br>' \
                             f'Please click the link below to Approve or Reject the request' \
                             f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;view_type=form&amp;model=petty.cash<br>' \
                             f'Kind regards<br> {self.employee_id.name}'

                # Update the template's email fields
                template.write({'email_to': recipient_email, 'subject': f'Petty Cash Request Raised- {self.id}',
                                'body_html': email_body})

                # Send the email
                template.send_mail(petty_cash.id, force_send=True)

                # Create a message in the chatter
                self.message_post(body=email_body, subject=f'Travel Request Raised- {self.id}')

    def submit(self):
        if self.pname == "Travel":
            print(self.pname)
            self.send_completed_email()
            self.write({'state': 'hod'})

        else:
            self.send_completed_email2()
            self.write({'state': 'hod'})

            # HR approval Wizad

    def hr_approval(self):
        if self.env.user.login == "hr@neiltd.com" or self.env.user.login == "info@neiltd.com":
            test_view = self.env.ref('internal-expense-request.hr_approval_comments')
            return {
                'type': 'ir.actions.act_window',
                'name': 'HR Comments',
                'res_model': 'approval.comment',
                'view_mode': 'form',
                'target': 'new',
                'view_id': test_view.id,
                'context': {
                    'Petty_id': self.id
                },
            }
        else:
            raise ValidationError('Only HR can approve at this stage')

    # MD approval Wizad - changing to finance

    def top_approval(self):
        if self.env.user.login == "accounts@neiltd.com" or self.env.user.login == "info@neiltd.com":
            test_view = self.env.ref('internal-expense-request.md_approval_comments')
            return {
                'type': 'ir.actions.act_window',
                'name': 'Finance Approval Comments',
                'res_model': 'approval.comment',
                'view_mode': 'form',
                'target': 'new',
                'view_id': test_view.id,
                'context': {
                    'Petty_id': self.id,  # Pass the current record's ID to the wizard
                },
            }
        else:
            raise ValidationError('Only MD can approve at this stage')

    def send_hr(self):
        template_id = self.env.ref('internal-expense-request.mail_template_hr')
        template_id.send_mail(self.id, force_send=True)

    def send_all(self):
        template_id = self.env.ref('internal-expense-request.mail_template_fully_approved')
        template_id.send_mail(self.id, force_send=True)
        print("sending to all")

    def send_md(self):
        template_id = self.env.ref('internal-expense-request.mail_template_md')
        template_id.send_mail(self.id, force_send=True)

    def send_finance(self):
        template_id = self.env.ref('internal-expense-request.mail_template_finance')
        template_id.send_mail(self.id, force_send=True)

    def send_finance_notice(self):
        template_id = self.env.ref('internal-expense-request.mail_template_finance_hr')
        template_id.send_mail(self.id, force_send=True)
