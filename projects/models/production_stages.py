from odoo import fields, models, api, _
from datetime import date, timedelta, datetime
from odoo.exceptions import ValidationError, AccessError, UserError


class ProductionStages(models.Model):
    _name = "production.stages"
    _description = 'NPSL Production stages'

    operation = fields.Char(string='Operation', required=True)
    ratio = fields.Integer(string='Ration in %', required=True)


class ProjectProductionStages(models.Model):
    _name = "production.stages.slave"
    _description = 'NPSL Production stages Slave List'

    operation = fields.Char(string='Operation')
    ratio = fields.Integer(string='Ration in %')
    stage_time = fields.Float(string='Time To Spend(Minutes)', readonly=True)
    product_name = fields.Text(string='Product(s) Name')
    complexity = fields.Selection(
        [(str(num), str(num)) for num in range(30, 101, 5)],
        string='Project Complexity'
    )
    project_ids = fields.Many2one('project.task', string='Parent Project')
    board_ids = fields.Many2one('guidelines', string='Parent Board')

    def action_set_complexity(self):
        if self.complexity:

            item_id = self.env.context.get('complexity_id')
            item = self.env['project.task'].browse(item_id)
            item.product_name = self.product_name
            item.complexity_set = True
            item.complexity_integer = int(self.complexity)
            if self.product_name:
                item.send_product_creation_request()
            # Creating production stages
            stages = self.env['production.stages'].search([])
            for each in stages:
                time_in_min = (each.ratio/100 * int(self.complexity)) * 60
                self.env['production.stages.slave'].create({
                    'operation': each.operation,
                    'ratio': each.ratio,
                    'stage_time':  time_in_min,
                    'project_ids': item.id,
                })
        else:
            raise ValidationError('Please select Project Complication')





