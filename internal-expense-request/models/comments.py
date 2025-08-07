from odoo.exceptions import ValidationError
from .petty import send_email

from odoo import api, fields, models, http


class ApprovalComments(models.TransientModel):
    _name = 'approval.comment'
    _description = 'Petty Cash Approval Comments Transient'

    hod_comments = fields.Text(string='HOD Comments')
    hr_comments = fields.Text(string='HR Comments')
    md_comments = fields.Text(string='Finance Comments')

    # Travel request extras
    transport_means = fields.Selection([('air', 'Air'), ('lan', 'Land')], string='Transport')
    trans_cost = fields.Float('Transport Cost(Ksh)')
    meals_cost = fields.Float('Meals Cost')
    accommodation_cost = fields.Float('Accommodation')
    any_other = fields.Text('Any Other Cost (Description)')
    others_cost = fields.Float('Cost For Any Other')
    total_cost = fields.Float('Total Budget Cost', compute='_compute_amount')
    ptname = fields.Selection([('Travel', 'Travel')], default='Travel')
    expense_typy = fields.Selection([('client', 'Client Side'), ('company', 'Company')], string='Expense Type')
    pay_transport = fields.Selection([('client', 'Client'), ('company', 'Company')],
                                     string='Transport Cost Paid By', readonly=False)
    pay_meals = fields.Selection([('client', 'Client'), ('company', 'Company'), ('n/a', 'Not Applicable')],
                                 string='Meals Cost Paid By', readonly=False)
    pay_accommodation = fields.Selection([('client', 'Client'), ('company', 'Company'), ('n/a', 'Not Applicable')],
                                         string='Accommodation Cost Paid By', readonly=False)
    pay_tran_pro = fields.Selection([('client', 'Client'), ('company', 'Company')], string='Cost Paid By',
                                    compute='compute_the_type')
    pay_meal_pro = fields.Selection([('client', 'Client'), ('company', 'Company'), ('n/a', 'Not Applicable')],
                                    string='Cost Paid By', compute='compute_the_type')
    pay_acc_pro = fields.Selection([('client', 'Client'), ('company', 'Company'), ('n/a', 'Not Applicable')],
                                   string='Cost Paid By', compute='compute_the_type')
    urgency = fields.Selection([('urgent', 'Urgent'), ('not_urgent', 'Not Urgent'), ('normal', 'Normal')],
                               string='Urgency')
    luggage = fields.Selection([('large', 'Large'), ('medium', 'Medium'), ('small', 'Small'), ('none', 'None')],
                               string='Luggage Size')
    tool_value = fields.Selection([('low', 'Low'), ('medium', 'Medium'), ('high', 'High')],
                                  string='Luggage Value')

    @api.depends('pay_tran_pro', 'pay_meal_pro', 'pay_acc_pro')
    def compute_the_type(self):
        item_id = self.env.context.get('Petty_id')
        petty_c = self.env['petty.cash'].browse(item_id)
        if petty_c:
            self.pay_tran_pro = petty_c.pay_transport
            self.pay_meal_pro = petty_c.pay_meals
            self.pay_acc_pro = petty_c.pay_accommodation

    @api.depends('trans_cost', 'meals_cost', 'accommodation_cost', 'others_cost')
    def _compute_amount(self):
        for expense in self:
            expense.total_cost = expense.trans_cost + expense.meals_cost + expense.accommodation_cost + expense.others_cost

    def hod_approve(self):
        item_id = self.env.context.get('Petty_id')
        petty_c = self.env['petty.cash'].browse(item_id)
        if petty_c.pname == "Travel":
            item_id = self.env.context.get('Petty_id')
            petty_c = self.env['petty.cash'].browse(item_id)
            petty_c.write({'state': 'hr'})
            petty_c.pay_transport = self.pay_transport
            petty_c.pay_meals = self.pay_meals
            petty_c.pay_meals = self.pay_meals
            petty_c.urgency = self.urgency
            petty_c.luggage = self.luggage
            petty_c.tool_value = self.tool_value
            petty_c.pay_accommodation = self.pay_accommodation
            petty_c.hod_comment = self.hod_comments
            petty_c.hod_date = fields.Date.today()

            # email to HR
            to = ['hr@neiltd.com ; rakhi@neiltd.com ; admin@neiltd.com']
            subject = f'Travel Request Raised - {petty_c.id}'
            accompanied_employees = [employee.name for employee in petty_c.accompanied]
            body = f'Dear Denis, <br><br>Kindly note that a travel request raised for the following:' \
                   f' {", ".join(accompanied_employees)}<br>' \
                   f'DETAILS<br>' \
                   f'Purpose Of Travel: {petty_c.purpose}<br> Destination: {petty_c.destination}<br> Departure Date: ' \
                   f'{petty_c.departure_date}<br> Return Date: {petty_c.return_date} <br> HOD Remarks:' \
                   f'{petty_c.hod_comment}<br><br>' \
                   f' Please click the link below to view the request<br>' \
                   f'https://odoo.neiltd.com/web#id={petty_c.id}&amp;view_type=form&amp;model=petty.cash' \
                   f'<br><br> Kind regards<br>' \
                   f'{petty_c.head_dep.name}'
            send_email(dat=petty_c, to=to, body=body, subject=subject)
        else:
            # petty_c.state = 'finance'
            petty_c.write({'state': 'finance'})
            petty_c.hod_comment = self.hod_comments
            petty_c.hod_date = fields.Date.today()
            petty_c.create_hr_expense()

            # email to Finance
            to = ['accounts02@neiltd.com ; accounts03@neiltd.com ; accounts04@neiltd.com']
            subject = f'Petty Cash Request Approved - {petty_c.id}'
            body = f'Dear Oscar,<br> ' \
                   f'<br>Kindly note that a petty cash request raised by {petty_c.employee_id.name} ' \
                   f'Details<br><br> ' \
                   f'Expense: {petty_c.product_id.name}<br>' \
                   f'Description : {petty_c.name}<br>' \
                   f'Unit Price:{petty_c.unit_amount}<br>' \
                   f'Quantity: {petty_c.quantity}<br><br>' \
                   f'<br>kindly facilitate <br>' \
                   f'https://odoo.neiltd.com/web#id={petty_c.id}&amp;view_type=form&amp;model=hr.expense' \
                   f'<br><br> Kind regards<br> {petty_c.head_dep}'
            send_email(dat=petty_c, to=to, body=body, subject=subject)

    def hr_approve(self):
        item_id = self.env.context.get('Petty_id')
        petty_c = self.env['petty.cash'].browse(item_id)
        petty_c.hr_comment = self.hr_comments
        petty_c.hr_date = fields.Date.today()
        if petty_c.pname == "Travel":
            petty_c.transport = self.transport_means
            petty_c.transport_cost = self.trans_cost
            petty_c.meals = self.meals_cost
            petty_c.accommodation = self.accommodation_cost
            petty_c.others = self.others_cost
            petty_c.total = self.total_cost
            petty_c.unit_amount = self.total_cost
            petty_c.any_other = self.any_other
            # petty_c.state = 'top'
            petty_c.write({'state': 'top'})

            # email to MD - Update it to finance
            to = ['accounts03@neiltd.com ; accounts04@neiltd.com ; accounts02@neiltd.com']
            subject = f'Travel Request Raised - {petty_c.id}'
            accompanied_employees = [employee.name for employee in petty_c.accompanied]
            body = f'Dear Finance Team, ' \
                   f'<br>{petty_c.employee_id.name} has raised a travel request for the following:<br>' \
                   f'{", ".join(accompanied_employees)}<br>' \
                   f'Purpose Of Travel: {petty_c.purpose}<br> Destination: {petty_c.destination}<br> Departure Date: ' \
                   f'{petty_c.departure_date}<br> Return Date: {petty_c.return_date} <br>' \
                   f' <br> HOD Remarks:' \
                   f'{petty_c.hod_comment}<br><br>' \
                   f'<b>Breakdown of travel Budget</b><br>' \
                   f'Purpose Of Travel: {petty_c.purpose}<br> Transport Cost: {petty_c.transport_cost}' \
                   f'<br> Meals: ' \
                   f'{petty_c.meals}<br> Accommodation: {petty_c.accommodation}<br>' \
                   f' Total Budget Amount KSH{petty_c.total}<br><br>' \
                   f'HR Remarks: {petty_c.hr_comment}<br>' \
                   f' Please click the link below to view the request<br>' \
                   f'https://odoo.neiltd.com/web#id={petty_c.id}&amp;view_type=form&amp;model=petty.cash' \
                   f'<br> Kind regards' \
                   f'<br> Nationwide HR'
            send_email(dat=petty_c, to=to, body=body, subject=subject)
        else:
            print('Not my process')

    def md_approve(self):
        item_id = self.env.context.get('Petty_id')
        petty_c = self.env['petty.cash'].browse(item_id)
        petty_c.md_comment = self.md_comments
        # petty_c.state = 'finance'
        petty_c.write({'state': 'finance'})
        petty_c.md_date = fields.Date.today()
        petty_c.create_hr_expense()

        # email to Finance - email notification to MD update
        to = ['niraj@neiltd.com ; hr@neiltd.com']
        subject = f'Travel Request Approved - {petty_c.id}'
        accompanied_employees = [employee.name for employee in petty_c.accompanied]
        body = f'Dear Niraj, ' \
               f'<br>Kindly note that a travel request for the following:' \
               f'{", ".join(accompanied_employees)}<br> ' \
               f'<b>DETAILS</b><br>' \
               f'Purpose Of Travel: {petty_c.purpose}<br> Destination: {petty_c.destination}<br> Departure Date: ' \
               f'{petty_c.departure_date}<br> Return Date: {petty_c.return_date} <br>' \
               f' Total Budget Amount KSH{petty_c.total}<br>Finance Remarks: {petty_c.md_comment}<br>' \
               f'Has been fully approved.' \
               f' Please click the link below to view the request<br>' \
               f'https://odoo.neiltd.com/web#id={petty_c.id}&amp;view_type=form&amp;model=hr.expense' \
               f'<br> Kind regards<br>' \
               f'Finance Team'

        send_email(dat=petty_c, to=to, body=body, subject=subject)

    def reject(self):
        item_id = self.env.context.get('Petty_id')
        petty_c = self.env['petty.cash'].browse(item_id)
        if self.env.user.login == "hr@neiltd.com" and petty_c.state == 'hr':
            # petty_c.state = 'refused'
            petty_c.write({'state': 'refused'})
            petty_c.hr_comment = self.hr_comments
            petty_c.hr_date = fields.Date.today()
        elif self.env.user.name == petty_c.head_dep.name and petty_c.state == 'hod':
            # petty_c.state = 'refused'
            petty_c.write({'state': 'refused'})
            petty_c.hod_comment = self.hod_comments
            petty_c.hod_date = fields.Date.today()
        elif self.env.user.login == "accounts@neiltd.com" and petty_c.state == 'top':
            # petty_c.state = 'refused'
            petty_c.write({'state': 'refused'})
            petty_c.md_date = fields.Date.today()
        else:
            raise ValidationError('You can not perform this action.')
