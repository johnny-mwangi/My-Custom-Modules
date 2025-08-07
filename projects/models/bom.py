import base64

from odoo.exceptions import ValidationError
from collections import defaultdict
from odoo import api, fields, models, http
from datetime import datetime, date, timedelta


class ProjectBOM(models.Model):
    _name = "project.boms"
    _description = 'Solar Project BOM Records'

    product_name = fields.Many2one('product.product', string='Product')
    description = fields.Text(string='Description')
    qty = fields.Float(string='Quantity')
    unit_of_measure = fields.Many2one('uom.uom', string='Unit', related='product_name.uom_po_id')
    available_qty = fields.Float(string='Available QTY', related='product_name.virtual_available')
    cost = fields.Float(string='Cost', related='product_name.list_price')
    parent_project = fields.Many2one('project.task', string='Prent Project')
    is_done = fields.Selection([('new', 'New'), ('adjusted', 'Adjusted'),
                                ('done', 'Done')], default='new', readonly=True)
    validated = fields.Selection([('no', 'Not Validated'), ('yes', 'Validated')], string='Is Validated', default='no',
                                 readonly=True)

    @api.onchange('product_name')
    def onchange_product_name(self):
        if self.product_name:
            self.description = self.product_name.name


class ToolsTrackingModel(models.Model):
    _name = "tool.tracking"
    _description = 'Solar Project Tools Tracking'

    product_name = fields.Many2one('product.product', string='Product')
    description = fields.Text(string='Description')
    qty = fields.Float(string='Quantity')
    available_qty = fields.Float(string='Available QTY', related='product_name.virtual_available')
    unit_of_measure = fields.Many2one('uom.uom', string='Unit', related='product_name.uom_po_id')
    cost = fields.Float(string='Cost', related='product_name.list_price')
    tools_parent = fields.Many2one('project.task', string='Prent Project')
    is_done = fields.Selection([('new', 'New'), ('done', 'Done')], default='new', readonly=True)
    validated = fields.Selection([('no', 'Not Validated'), ('yes', 'Validated')], string='Is Validated', default='no',
                                 readonly=True)

    @api.onchange('product_name')
    def onchange_product_name(self):
        if self.product_name:
            self.description = self.product_name.name


# Adding an id field in stock. picking model
class AddProjectField(models.Model):
    _inherit = 'stock.picking'

    project_id = fields.Many2one('project.task', string="Project IDs")
    gate_pass_sent = fields.Selection([('not_sent', 'Not Sent'), ('sent', 'Sent')], default='not_sent')

    def action_send_gate_pass(self):
        if not self.backorder_id and self.origin == 'SOLDEL' or self.origin == 'TOTOP':
            if self.gate_pass_sent == 'not_sent':
                self.gate_pass_sent = 'sent'
                template = self.env.ref('projects.issuing_material_and_tools_email')
                email_body = f'Dear NEI Security,<br>' \
                             f'Please be informed that a gate pass for Solar Project Material/Tools ' \
                             f'has been issued to Solar Team.' \
                             f'<br> Please open the attachment to view the list of materials.'

                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'sec_neiltd@outlook.com',  # Email to NEI Security
                    'subject': 'Project Materials/Tools Gate Pass',
                    'body_html': email_body
                })

                template.send_mail(self.id, force_send=True)
            else:
                print('The material gate pass is sent')

        elif not self.backorder_id and self.origin == 'TOTONP':
            if self.gate_pass_sent == 'not_sent':
                self.gate_pass_sent = 'sent'
                template = self.env.ref('projects.issuing_material_and_tools_email')
                email_body = f'Dear NEI Security,<br>' \
                             f'Please be informed that a gate pass for NPSL Project Tools ' \
                             f'has been issued to NPSL Team.' \
                             f'<br> Please open the attachment to view the list of materials.'

                template.write({
                    'email_from': 'info@neiltd.com',
                    'email_to': 'sec_neiltd@outlook.com',  # Email to NEI Security
                    'subject': 'NPSL Project Tools Gate Pass',
                    'body_html': email_body
                })

                template.send_mail(self.id, force_send=True)
            else:
                print('The material gate pass is sent')

    def button_validate(self):
        res = super(AddProjectField, self).button_validate()
        if not self.backorder_id and self.origin == 'SOLDEL' or self.origin == 'TOTOP':
            if self.origin == 'SOLDEL':
                for each in self.move_ids_without_package:
                    to_update = self.env['project.boms'].search([('id', '=', each.bom_id_field)])
                    to_update.validated = 'yes'
            elif self.origin == 'TOTOP':
                for each in self.move_ids_without_package:
                    to_update = self.env['tool.tracking'].search([('id', '=', each.tool_id_field)])
                    to_update.validated = 'yes'
            elif self.origin == 'TOTONP':
                for each in self.move_ids_without_package:
                    to_update = self.env['tool.tracking'].search([('id', '=', each.tool_id_field)])
                    to_update.validated = 'yes'
        return res


# Field to help in the quantity adjustments
class StockMoveQuantity(models.Model):
    _inherit = 'stock.move'

    bom_id_field = fields.Integer(string="Filter IDs")
    tool_id_field = fields.Integer(string="Filter IDs")


class ClassBOmInheritance(models.Model):
    _inherit = 'mrp.bom'

    material_cost = fields.Float(string='Material Cost', compute='get_the_total_material_cost')

    def get_the_total_material_cost(self):
        if self.bom_line_ids:
            print('Am in')
            for each in self.bom_line_ids:
                bom_cost = [record.material_price for record in self.bom_line_ids]
                sum_of_cost = sum(bom_cost)
                self.material_cost = sum_of_cost/self.product_qty
        else:
            self.material_cost = 0.00


class BomLineItems(models.Model):
    _inherit = 'mrp.bom.line'

    material_price = fields.Float(string='Material Cost', compute='get_the_total_material_cost')

    def get_the_total_material_cost(self):
        for each in self:
            total_price = each.product_id.standard_price * each.product_qty
            each.material_price = total_price


