# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

import logging

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    landing_ids = fields.Many2many(
        'stock.landed.cost', string='Landed',
        copy=False)
    location_rate = fields.Many2one('location.rates', string='Location')
    depot_locations = fields.Many2one('depot.locations', string='Depot Location')
    type = fields.Selection([('incoming', 'Receipt'), ('internal', 'Internal'), ('outgoing','Delivery'),
                             ('mrp_operation', 'Manufacturing')], related='picking_type_id.code', string='Type')

    consign_value = fields.Float(string='Consignment Value')

    def action_open_landed_cost(self):
        view = self.env.ref('stock_picking_landed_cost.consignment_value_view')
        return {
            'name': 'Enter Consignment Value',
            'view_mode': 'form',
            'res_model': 'consignment.ids',
            'view_id': view.id,
            'type': 'ir.actions.act_window',
            'target': 'new',
            'context': {
                'stock_picking': self.id,
            },
        }


    def once_consign_is_done(self):
        view = self.env.ref('stock_landed_costs.view_stock_landed_cost_form')
        # Check if there is a bill created
        landed_cost = self.env['stock.landed.cost'].search([('picking_ids', 'in', self.id)])
        if landed_cost:
            return {
                'name': 'Landed Costs',
                'view_mode': 'form',
                'res_model': 'stock.landed.cost',
                'view_id': view.id,
                'type': 'ir.actions.act_window',
                'res_id': landed_cost.id,
            }
        # This is Transport Cost Bill
        if self.state != 'done':
            raise ValidationError(f'{self.name} is not validated yet!!')
        self.ensure_one()

        # Create the main landed cost record
        for record in self:
            landed_cost_id = self.env['stock.landed.cost'].create({
                'target_model': 'picking',
                'picking_ids': [(4, record.id)],
                'date': fields.Date.today(),
            })
            for each in record.move_ids_without_package:
                for x in each.product_id.product_tax_ids:
                    if x.computation_mode == 'consign_value':
                        cost = x.tax_rate_ids * self.consign_value
                    else:
                        cost = x.tax_rate_ids * each.quantity
                    self.env['stock.landed.cost.lines'].create({
                        'product_id': x.id,
                        'name': x.name,
                        'split_method': 'by_current_cost_price',
                        'price_unit': cost,
                        'cost_id': landed_cost_id.id,
                    })
                    print('Sub record created')
        return {
            'name': 'Landed Costs',
            'view_mode': 'form',
            'res_model': 'stock.landed.cost',
            'view_id': view.id,
            'type': 'ir.actions.act_window',
            'res_id': landed_cost_id.id,
        }
        # If the transfer is internal...

    def action_create_open_transport_bill(self):
        # this is checking if the user has selected a location
        if not self.location_rate:
            raise ValidationError('Please select a Location')
        # view = self.env.ref('view_move_form')
        # Check if there is a bill created
        vendor_bill = self.env['account.move'].search([('transfer_ids', '=', self.id)])
        if vendor_bill:
            print('Vendor bill available')
            return {
                'name': 'Vendor Bills',
                'view_mode': 'form',
                'res_model': 'account.move',
                # 'view_id': view.id,
                'type': 'ir.actions.act_window',
                'res_id': vendor_bill.id,
            }
        # This is to check if the transfer uis validated
        if self.state != 'done':
            raise ValidationError(f'{self.name} is not validated yet!!')
        # Create the main vendor bill record
        for record in self:
            print('creating main')
            vendor_bill_ids = self.env['account.move'].create({
                'ref': record.name,
                'transfer_ids': record.id,
                'invoice_date': fields.Date.today(),
                'move_type': 'in_invoice',
            })
            # Creating vendor lines
            for each in record.move_ids_without_package:
                product_ids = self.env['product.product'].search([('categ_id.name', '=', 'Catering Charges')])
                if not product_ids:
                    raise ValidationError('Please make sure there is a product in Catering Charges product category!!')
                for x in product_ids:
                    print('creating sub')
                    self.env['account.move.line'].create({
                        'product_id': x.id,
                        'name': x.name,
                        'quantity': each.quantity,
                        # 'account_id': 1,
                        'price_unit': record.location_rate.rates,
                        'move_id': vendor_bill_ids.id,
                    })
        # return self.env.ref('account.action_move_in_invoice_type').read()[0]
        return {
            'name': 'Vendor Bill',
            'view_mode': 'form',
            'res_model': 'account.move',
            # 'view_id': view.id,
            'type': 'ir.actions.act_window',
            'res_id': vendor_bill_ids.id,
        }

    def action_create_kpc_bill(self):
        #action to check if location is set
        if not  self.depot_locations:
            raise ValidationError('Please insert a depot location ')
        
        #check if the record exists
        vendor_bill = self.env['account.move'].search([('depot_ids', '=', self.id)])
        if vendor_bill:
            return {
                'name': 'Vendor Bills',            
                'view_mode': 'form',            
                'res_model': 'account.move',
                'type': 'ir.actions.act_window',
                'res_id': vendor_bill.id,
            }
        
        # This is to check if the transfer is validated
        if self.state != 'done':
            raise ValidationError(f'{self.name} is not validated yet!!')
        
        # Create vendor bills for depot locations
        for record in self:
                print('creating main')
                vendor_bill_ids = self.env['account.move'].create({
                    'ref': record.name,
                    'depot_ids': record.id,
                    'invoice_date': fields.Date.today(),
                    'move_type': 'in_invoice',
                })

        #The above are the bill details
        #The below are the vendor bill line details
                for each in record.move_ids_without_package:
                    product_ids = self.env['product.product'].search([('categ_id.name', '=', 'Depot Charges')])
                    if not product_ids:
                        raise ValidationError('Please make sure there is a product in Depot Charges product category!!')
                    for kpc in product_ids:
                        
                        self.env['account.move.line'].create({
                            'product_id': kpc.id,
                            'name': kpc.name,
                            'quantity': each.quantity,
                            # 'account_id': 1,
                            'price_unit': record.depot_locations.rates,
                            'move_id': vendor_bill_ids.id, #Matches the vendor line with the parent id
                        })

        return {
            'name': 'Vendor Bills',            
            'view_mode': 'form',            
            'res_model': 'account.move',
            'type': 'ir.actions.act_window',
            'res_id': vendor_bill_ids.id,
        }               


class AccountMoveInherited(models.Model):
    _inherit = 'account.move'

    transfer_ids = fields.Many2one('stock.picking', string='Transfer')
    depot_ids = fields.Many2one('stock.picking', string='Transfer')



class ConsignmentIdsModel(models.TransientModel):
    _name = 'consignment.ids'
    _description = 'Model to pick Consignment value'

    consign_value = fields.Float(string='Consignment Value')

    def set_consignment_value(self):
        item_id = self.env.context.get('stock_picking')
        item = self.env['stock.picking'].browse(item_id)
        if self.consign_value > 0:
            item.consign_value = self.consign_value
            view = self.env.ref('stock_landed_costs.view_stock_landed_cost_form')
            # Check if there is a bill created
            landed_cost = self.env['stock.landed.cost'].search([('picking_ids', 'in', item.id)])
            if landed_cost:
                return {
                    'name': 'Landed Costs',
                    'view_mode': 'form',
                    'res_model': 'stock.landed.cost',
                    'view_id': view.id,
                    'type': 'ir.actions.act_window',
                    'res_id': landed_cost.id,
                }
            # This is for receipt Gava
            if item.state != 'done':
                raise ValidationError(f'{item.name} is not validated yet!!')
            self.ensure_one()

            # Create the main landed cost record
            for record in item:
                landed_cost_id = self.env['stock.landed.cost'].create({
                    'target_model': 'picking',
                    'picking_ids': [(4, record.id)],
                    'date': fields.Date.today(),
                })
                for each in record.move_ids_without_package:
                    for x in each.product_id.product_tax_ids:
                        if x.computation_mode == 'consign_value':
                            cost = x.tax_rate_ids * item.consign_value
                        else:
                            cost = x.tax_rate_ids * each.quantity
                        self.env['stock.landed.cost.lines'].create({
                            'product_id': x.id,
                            'name': x.name,
                            'split_method': 'by_current_cost_price',
                            'price_unit': cost,
                            'cost_id': landed_cost_id.id,
                        })
                        print('Sub record created')
            return {
                'name': 'Landed Costs',
                'view_mode': 'form',
                'res_model': 'stock.landed.cost',
                'view_id': view.id,
                'type': 'ir.actions.act_window',
                'res_id': landed_cost_id.id,
            }
        else:
            raise ValidationError('Please input consignment Value')



