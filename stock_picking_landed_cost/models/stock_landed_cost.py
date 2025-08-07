# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, tools, _
from odoo.exceptions import UserError
import logging

_logger = logging.getLogger(__name__)
from collections import defaultdict
from odoo.tools.float_utils import float_is_zero


class LandedCost(models.Model):
    _inherit = 'stock.landed.cost'


    @api.onchange('vendor_bill_id')
    def onchange_vendor_bill_id(self):
        for l_cost in self:
            move_vals = []
            if l_cost.vendor_bill_id:
                for m_line in l_cost.vendor_bill_id.invoice_line_ids.filtered(lambda x:x.is_landed_costs_line == True):
                    move_vals.append((0,0,{'product_id':m_line.product_id.id,'price_unit':m_line.price_subtotal,'account_id':m_line.account_id.id,'name':m_line.name,'split_method':'equal'}))

                l_cost.cost_lines.unlink()
                l_cost.cost_lines = move_vals
            else:
                l_cost.cost_lines.unlink()



    @api.model
    def default_get(self, default_fields):
        """ Compute default partner_bank_id field for 'out_invoice' type,
        using the default values computed for the other fields.
        """
        res = super(LandedCost, self).default_get(default_fields)

        if self._context.get('default_picking_id') is not None:
            res['picking_ids'] = [self._context.get('default_picking_id')]

        return res

    def get_valuation_lines(self):
        """
        Override for allowing Average value inventory.
        :return: list of new line values
        """
        lines = []

        for move in self.mapped('picking_ids').mapped('move_ids_without_package'):
            # Only allow for real time valuated products with 'average' or 'fifo' cost
            # if move.product_id.valuation != 'real_time' or move.product_id.cost_method not in ('fifo', 'average'):
            #     continue
            vals = {
                'product_id': move.product_id.id,
                'move_id': move.id,
                'quantity': move.product_qty,
                'former_cost': move.product_id.standard_price,
                'weight': move.product_id.weight * move.product_qty,
                'volume': move.product_id.volume * move.product_qty
            }
            lines.append(vals)

        if not lines and self.mapped('picking_ids'):
            raise UserError(_(
                'The selected picking does not contain any move that would be impacted by landed costs. Landed costs '
                'are only possible for products configured in real time valuation with real price costing method. '
                'Please make sure it is the case, or you selected the correct picking'))
        return lines

    def button_validate(self):
        if self.picking_ids and self.picking_ids[0].picking_type_id.code == 'internal':
            self._check_can_validate()
            cost_without_adjusment_lines = self.filtered(lambda c: not c.valuation_adjustment_lines)
            if cost_without_adjusment_lines:
                cost_without_adjusment_lines.compute_landed_cost()
            if not self._check_sum():
                raise UserError(_('Cost and adjustments lines do not match. You should maybe recompute the landed costs.'))

            for cost in self:
                cost = cost.with_company(cost.company_id)
                move = self.env['account.move']
                move_vals = {
                    'journal_id': cost.account_journal_id.id,
                    'date': cost.date,
                    'ref': cost.name,
                    'line_ids': [],
                    'move_type': 'entry',
                }
                valuation_layer_ids = []
                cost_to_add_byproduct = defaultdict(lambda: 0.0)
                product_vals = []
                for line in cost.valuation_adjustment_lines.filtered(lambda line: line.move_id):
                    remaining_qty = sum(line.move_id.stock_valuation_layer_ids.mapped('remaining_qty'))
                    linked_layer = line.move_id.stock_valuation_layer_ids[:1]
                    # Prorate the value at what's still in stock
                    cost_to_add = (remaining_qty / line.move_id.quantity) * line.additional_landed_cost
                    if not cost.company_id.currency_id.is_zero(cost_to_add):
                        valuation_layer = self.env['stock.valuation.layer'].create({
                            'value': cost_to_add,
                            'unit_cost': 0,
                            'quantity': 0,
                            'remaining_qty': 0,
                            'stock_valuation_layer_id': linked_layer.id,
                            'description': cost.name,
                            'stock_move_id': line.move_id.id,
                            'product_id': line.move_id.product_id.id,
                            'stock_landed_cost_id': cost.id,
                            'company_id': cost.company_id.id,
                        })
                        linked_layer.remaining_value += cost_to_add
                        valuation_layer_ids.append(valuation_layer.id)
                    else:
                        cost_to_add = line.additional_landed_cost
                        valuation_layer = self.env['stock.valuation.layer'].create({
                            'value': line.additional_landed_cost,
                            'unit_cost': 0,
                            'quantity': 0,
                            'remaining_qty': 0,
                            'stock_valuation_layer_id': linked_layer.id,
                            'description': cost.name,
                            'stock_move_id': line.move_id.id,
                            'product_id': line.move_id.product_id.id,
                            'stock_landed_cost_id': cost.id,
                            'company_id': cost.company_id.id,
                        })
                        linked_layer.remaining_value += cost_to_add
                        valuation_layer_ids.append(valuation_layer.id)
                    # Update the AVCO/FIFO
                    product = line.move_id.product_id
                    if product.cost_method in ['average', 'fifo']:
                        cost_to_add_byproduct[product] += cost_to_add
                    # Products with manual inventory valuation are ignored because they do not need to create journal entries.
                    if product.valuation != "real_time":
                        continue
                    # `remaining_qty` is negative if the move is out and delivered proudcts that were not
                    # in stock.
                    qty_out = 0
                    if line.move_id._is_in():
                        qty_out = line.move_id.quantity - remaining_qty
                    elif line.move_id._is_out():
                        qty_out = line.move_id.quantity
                    move_vals['line_ids'] += line._create_accounting_entries(move, qty_out)
                    # product_vals.append({line.move_id.product_id.id:line.move_id.quantity})
                # batch standard price computation avoid recompute quantity_svl at each iteration
                products = self.env['product.product'].browse(p.id for p in cost_to_add_byproduct.keys()).with_company(cost.company_id)
                for product in products:  # iterate on recordset to prefetch efficiently quantity_svl
                    if cost.picking_ids.move_ids_without_package:
                        quantity = sum(cost.picking_ids.move_ids_without_package.filtered(lambda x:x.product_id == product).mapped('quantity'))
                        if not float_is_zero(quantity, precision_rounding=product.uom_id.rounding):
                            product.sudo().with_context(disable_auto_svl=True).standard_price += cost_to_add_byproduct[product] / quantity

                move_vals['stock_valuation_layer_ids'] = [(6, None, valuation_layer_ids)]
                # We will only create the accounting entry when there are defined lines (the lines will be those linked to products of real_time valuation category).
                cost_vals = {'state': 'done'}
                if move_vals.get("line_ids"):
                    move = move.create(move_vals)
                    cost_vals.update({'account_move_id': move.id})
                cost.write(cost_vals)
                if cost.account_move_id:
                    move._post()
                cost.reconcile_landed_cost()
            return True
        else:
            self._check_can_validate()
            cost_without_adjusment_lines = self.filtered(lambda c: not c.valuation_adjustment_lines)
            if cost_without_adjusment_lines:
                cost_without_adjusment_lines.compute_landed_cost()
            if not self._check_sum():
                raise UserError(_('Cost and adjustments lines do not match. You should maybe recompute the landed costs.'))

            for cost in self:
                cost = cost.with_company(cost.company_id)
                move = self.env['account.move']
                move_vals = {
                    'journal_id': cost.account_journal_id.id,
                    'date': cost.date,
                    'ref': cost.name,
                    'line_ids': [],
                    'move_type': 'entry',
                }
                valuation_layer_ids = []
                cost_to_add_byproduct = defaultdict(lambda: 0.0)
                for line in cost.valuation_adjustment_lines.filtered(lambda line: line.move_id):
                    remaining_qty = sum(line.move_id.stock_valuation_layer_ids.mapped('remaining_qty'))
                    linked_layer = line.move_id.stock_valuation_layer_ids[:1]

                    # Prorate the value at what's still in stock
                    cost_to_add = (remaining_qty / line.move_id.quantity) * line.additional_landed_cost
                    if not cost.company_id.currency_id.is_zero(cost_to_add):
                        valuation_layer = self.env['stock.valuation.layer'].create({
                            'value': cost_to_add,
                            'unit_cost': 0,
                            'quantity': 0,
                            'remaining_qty': 0,
                            'stock_valuation_layer_id': linked_layer.id,
                            'description': cost.name,
                            'stock_move_id': line.move_id.id,
                            'product_id': line.move_id.product_id.id,
                            'stock_landed_cost_id': cost.id,
                            'company_id': cost.company_id.id,
                        })
                        linked_layer.remaining_value += cost_to_add
                        valuation_layer_ids.append(valuation_layer.id)
                    # Update the AVCO/FIFO
                    product = line.move_id.product_id
                    if product.cost_method in ['average', 'fifo']:
                        cost_to_add_byproduct[product] += cost_to_add
                    # Products with manual inventory valuation are ignored because they do not need to create journal entries.
                    if product.valuation != "real_time":
                        continue
                    # `remaining_qty` is negative if the move is out and delivered proudcts that were not
                    # in stock.
                    qty_out = 0
                    if line.move_id._is_in():
                        qty_out = line.move_id.quantity - remaining_qty
                    elif line.move_id._is_out():
                        qty_out = line.move_id.quantity
                    move_vals['line_ids'] += line._create_accounting_entries(move, qty_out)

                # batch standard price computation avoid recompute quantity_svl at each iteration
                products = self.env['product.product'].browse(p.id for p in cost_to_add_byproduct.keys()).with_company(cost.company_id)
                for product in products:  # iterate on recordset to prefetch efficiently quantity_svl
                    if not float_is_zero(product.quantity_svl, precision_rounding=product.uom_id.rounding):
                        product.sudo().with_context(disable_auto_svl=True).standard_price += cost_to_add_byproduct[product] / product.quantity_svl
                move_vals['stock_valuation_layer_ids'] = [(6, None, valuation_layer_ids)]
                # We will only create the accounting entry when there are defined lines (the lines will be those linked to products of real_time valuation category).
                cost_vals = {'state': 'done'}
                if move_vals.get("line_ids"):
                    move = move.create(move_vals)
                    cost_vals.update({'account_move_id': move.id})
                cost.write(cost_vals)
                if cost.account_move_id:
                    move._post()
                cost.reconcile_landed_cost()
            return True

