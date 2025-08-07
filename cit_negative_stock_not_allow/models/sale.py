# -*- coding: utf-8 -*-
##############################################################################
#                                                                            #
# Part of Caret IT Solutions Pvt. Ltd. (Website: www.caretit.com).           #
# See LICENSE file for full copyright and licensing details.                 #
#                                                                            #
##############################################################################

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    """ Inherit Sale Order Model"""
    _inherit = "sale.order"

    def action_confirm(self):
        """Overwrite This method to display Error Message if order line has more
        quantity than the available quantity of product."""
        for line in self.order_line:
            product = line.product_id
            quantity = line.product_uom_qty

            quant_obj = self.env['stock.quant'].search([
                ('product_id', '=', product.id),
                ('on_hand', '=', True)
            ])
            quant_total_avail_quantity = sum(quant_obj.mapped('available_quantity'))

            # Get the first BOM if available
            bom_pro = product.bom_ids[:1]

            if bom_pro and bom_pro.type == 'phantom':
                if bom_pro and quantity > quant_total_avail_quantity:
                    bom_pro = bom_pro[0]  # Select the first BOM
                    for bom_line_id in bom_pro.bom_line_ids:
                        component_product = bom_line_id.product_id

                        quant_obj = self.env['stock.quant'].search([
                            ('product_id', '=', component_product.id),
                            ('on_hand', '=', True)
                        ])
                        quant_total_avail_quantity = sum(
                            quant_obj.mapped('available_quantity'))

                        factor = bom_line_id.product_qty / bom_pro.product_qty
                        if quantity * factor > quant_total_avail_quantity \
                                and not component_product.allow_negative_stock_mrp:
                            raise ValidationError(
                                _("You cannot create an invoice for this Product('%s') "
                                  "because the stock level of the product is negative [%s] and "
                                  "negative stock is not allowed for this product pro.")
                                % (
                                    bom_line_id.product_id.display_name,
                                    quant_total_avail_quantity - quantity * factor,
                                )
                            )

            if product.type == 'product' and product.allow_negative_stock_mrp != True:
                quant_obj = self.env['stock.quant'].search([
                    ('product_id', '=', product.id),
                    ('on_hand', '=', True)
                ])
                quant_total_avail_quantity = sum(quant_obj.mapped('available_quantity'))

                if not product.bom_ids:
                    if line.product_uom_qty > quant_total_avail_quantity:
                        raise ValidationError(
                            _("You Can not create an invoice for this Product('%s') "
                              "because the stock level of the product negative [%s] "
                              "and negative stock is not allowed for this product max. ")
                            % (
                                product.display_name,
                                quant_total_avail_quantity - line.product_uom_qty
                            )
                        )

                if product.bom_ids:
                    for bom_id in product.bom_ids:
                        if bom_id.type != 'phantom':
                            if line.product_uom_qty > quant_total_avail_quantity:
                                print('here')
                                print(quant_total_avail_quantity)
                                raise ValidationError(
                                    _("You Can not create an invoice for this "
                                      "Product('%s') because the stock level of the "
                                      "product negative [%s] and negative stock is not "
                                      "allowed for this product plus. ")
                                    % (
                                        product.display_name,
                                        quant_total_avail_quantity - line.product_uom_qty
                                    )
                                )

        return super(SaleOrder, self).action_confirm()
