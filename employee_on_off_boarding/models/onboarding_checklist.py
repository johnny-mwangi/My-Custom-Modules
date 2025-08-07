from odoo import models, fields


class OnboardingChecklist(models.Model):
    _name = "onboarding.checklist"
    _description = "Employee Onboarding Checklist Model"
    _order = "id desc"
    _rec_name = 'employee_id'

    employee_id = fields.Many2one('hr.employee', string='Employee Name')
    id_number = fields.Char(string='ID')
    department = fields.Many2one('hr.department', string='Department')
    designation = fields.Many2one('hr.job', string='Position')
    join_date = fields.Date(string='Date Of Joining')
    phone = fields.Char(string='Phone Number')
    # Terms of engagement
    offer_letter = fields.Char(string='Status')
    cont_agreement = fields.Char(string='Status')
    job_description = fields.Char(string='Status')
    nda_signing = fields.Char(string='Status')
    # HR Documentation
    job_application = fields.Char(string='Status')
    cover_letter = fields.Char(string='Status')
    academic_certificate = fields.Char(string='Status')
    bio_data = fields.Char(string='Status')
    statutory = fields.Char(string='Status')
    bank = fields.Char(string='Status')
    background = fields.Char(string='Status')
    identification = fields.Char(string='Status')
    biometric = fields.Char(string='Status')
    # Orientation and induction
    organization_structure = fields.Char(string='Status')
    rules = fields.Char(string='Status')
    policies = fields.Char(string='Status')
    hse_policies = fields.Char(string='Status')
    environment = fields.Char(string='Status')
    emergency = fields.Char(string='Status')
    # Issuance of tools
    tools = fields.Char(string='Status')
    laptop = fields.Char(string='Status')
    email = fields.Char(string='Status')
    mobile = fields.Char(string='Status')
    work_station = fields.Char(string='Status')
    stationary = fields.Char(string='Status')
    locker = fields.Char(string='Status')
    ppe = fields.Char(string='Status')
    # Well Welfare
    lunch = fields.Char(string='Status')
    car = fields.Char(string='Status')
    # Department Handover
    introduction = fields.Char(string='Status')
    email_introduction = fields.Char(string='Status')



class OffboardingChecklist(models.Model):
    _name = "offboarding.checklist"
    _description = "Employee Offboarding Checklist Model"
    _order = "id desc"
    _rec_name = 'employee_id'

    employee_id = fields.Many2one('hr.employee', string='Employee Name')
    id_number = fields.Char(string='ID')
    department = fields.Many2one('hr.department', string='Department')
    designation = fields.Many2one('hr.job', string='Position')
    join_date = fields.Date(string='Date Of Joining')
    phone = fields.Char(string='Phone Number')
    handover_attachment = fields.Binary(string='Handover Form Attachment')
    # Documentation
    resignation = fields.Char(string='Status')
    termination_letter = fields.Char(string='Status')
    # communication
    manager_notified = fields.Char(string='Status')
    employee_notified = fields.Char(string='Status')
    customers_notified = fields.Char(string='Status')
    # Company Asset
    phone_returned = fields.Char(string='Status')
    laptop = fields.Char(string='Status')
    ppe = fields.Char(string='Status')
    car = fields.Char(string='Status')
    # Compensation
    last_pay = fields.Char(string='Status')
    outstanding = fields.Char(string='Status')
    # Transition
    designating = fields.Char(string='Status')
    write_up = fields.Char(string='Status')
    # Exit Interview
    exit_interview = fields.Char(string='Status')
    after_survey = fields.Char(string='Status')
    data_analysis = fields.Char(string='Status')
    retrieve_insight = fields.Char(string='Status')