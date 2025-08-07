from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    product_tax_ids = fields.Many2many('product.product', string="Product Variants",
                                       domain="[('detailed_type', '=', 'service')]")


class ProductProduct(models.Model):
    _inherit = 'product.product'

    tax_rate_ids = fields.Float(string='Tax Rate')
    computation_mode = fields.Selection([('consign_volume', 'Consignment Volume'), ('consign_value','Total Customs Value')], string='Computation Mode')
