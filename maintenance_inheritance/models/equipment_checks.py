from odoo import api, fields, models, http
from odoo.exceptions import ValidationError
from datetime import datetime, date, timedelta


class AssetCheck(models.Model):
    _name = "check.asset"
    _description = 'Form Log Model'

    preventive_id = fields.Many2one('maintenance.request', string='Relation ID', required=True)
    # equipment_name = fields.Char(string='Trial')
    asset_name = fields.Many2one('maintenance.equipment', string='Asset Name', required=False)
    test = fields.Text(string='Test')
    frequency = fields.Many2one('frequency.model', string='Frequency')
    remarks = fields.Text(string='Assessment Remarks')
    state = fields.Selection([('new', 'Not Checked'), ('checked', 'Checked')], default='new',
                             string='Condition Check', readonly=True)
    pass_condition = fields.Selection([('pass', 'Pass'), ('fail', 'Failed')], string='Condition', readonly=True)

    def check_condition(self):
        self.state = 'checked'
        self.pass_condition = 'pass'

    def failed_condition(self):
        self.state = 'checked'
        self.pass_condition = 'fail'


class FrequencyModel(models.Model):
    _name = "frequency.model"
    _description = 'Frequency Model'

    name = fields.Selection([('Daily', 'Daily'), ('Weekly', 'Weekly'),
                             ('Semi Monthly', 'Semi Monthly'), ('Monthly', 'Monthly'),
                             ('Quarterly', 'Quarterly'), ('Semi Annually', 'Semi Annually'),
                             ('Annually', 'Annually')], string='Frequency Type', required=True)
    day_no = fields.Integer(string='Number Of Days', required=False)


class AssessmentQuestions(models.Model):
    _name = "assessment.questions"
    _description = 'Asset Assessment Questions Model'

    asset_name = fields.Many2one('maintenance.equipment', string='Asset Name', required=False)
    name = fields.Char(string='Asset Name', related='asset_name.name')
    test = fields.Text(string='Test', required=False)
    check_list = fields.One2many('add.line', 'preventive_id', string='Test Relation')
    frequency = fields.Many2one('frequency.model', string='Frequency', required=True)

    def name_get(self):
        result = []
        for record in self:
            frequency_name = record.frequency.name
            result.append((record.id, frequency_name))
        return result

    next_maintenance_date = fields.Datetime(string='Next Maintenance Date')

    @api.depends('frequency')
    @api.onchange('frequency')
    def set_maintenance_date(self):
        for record in self:
            if record.frequency:
                if record.frequency.name == 'Daily':
                    record.next_maintenance_date = fields.Datetime.now() + timedelta(days=1)
                elif record.frequency.name == 'Weekly':
                    record.next_maintenance_date = fields.Datetime.now() + timedelta(weeks=1)
                elif record.frequency.name == 'Semi Monthly':
                    record.next_maintenance_date = fields.Datetime.now() + timedelta(days=15)
                elif record.frequency.name == 'Monthly':
                    record.next_maintenance_date = fields.Datetime.now() + timedelta(days=30)
                elif record.frequency.name == 'Quarterly':
                    record.next_maintenance_date = fields.Datetime.now() + timedelta(days=90)
                elif record.frequency.name == 'Semi Annually':
                    record.next_maintenance_date = fields.Datetime.now() + timedelta(days=182)
                elif record.frequency.name == 'Annually':
                    record.next_maintenance_date = fields.Datetime.now() + timedelta(days=365)


class AddLine(models.Model):
    _name = 'add.line'
    _description = 'Equipment Checklist Repeating Item'

    test = fields.Text(string='Test')
    preventive_id = fields.Many2one('assessment.questions', string='Parent ID', required=True)
