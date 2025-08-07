from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SelectionDynamic(models.Model):
    _name = 'selection.items'
    _description = 'Model For Selection Fields'

    field_type = fields.Selection([('manufacturer', 'Graphics/RAM Manufacturer'), ('f_factor', 'Form Factor'),
                                   ('Component_it', 'Component Type'), ('peripheral_it', 'Peripheral Type')],
                                  required=True)
    name = fields.Char(string='Name', required=True)


class DisposeAsset(models.TransientModel):
    _name = 'dispose.asset'
    _description = 'Asset Disposal Transient Model'

    disposal_reason = fields.Selection([('faulty', 'Faulty'), ('sold', 'Sold')], string='Disposal Reason')
    remarks = fields.Text(string='Additional Remarks')
    sold_to = fields.Char(string='Sold To')

    def dispose_asset(self):
        if self.disposal_reason:
            item_id = self.env.context.get('asset_id')
            item = self.env['peripherals'].browse(item_id)
            item.faulty_asset()
            item.disposal_reason = self.disposal_reason
            item.remarks = self.remarks
            item.sold_to = self.sold_to
            main = self.env['asset.item'].search([('serial_number', '=', item.serial_number)])
            picking = self.env['stock.picking.type'].search([('name', '=', 'Peripheral Asset Issuance'),
                                                             ('sequence_code', '=', 'PER/ASS')])
            picking_source = self.env['stock.location'].search([('name', '=', 'IT Inventory')])
            final = self.env['stock.location'].search([('name', '=', 'Scrap')])
            if final:
                stock_picking = self.env['stock.picking'].create({
                    'picking_type_id': picking.id,
                    'location_id': picking_source.id,
                    'location_dest_id': final.id,
                    'origin': 'IT Inventory',
                    'peripheral_asset': item.id
                })
                for record in item:
                    stock_move = self.env['stock.move'].create({
                        'name': record.asset_name.name,
                        'product_id': record.asset_name.id,
                        'product_uom_qty': 1,
                        'picking_id': stock_picking.id,
                        'product_uom': record.asset_name.uom_id.id,
                        'location_id': picking_source.id,
                        'location_dest_id': final.id,
                    })
                stock_picking.action_confirm()
        else:
            raise ValidationError('Reason for disposal must be provided')

    def dispose_asset_main(self):
        if self.disposal_reason:
            item_id = self.env.context.get('it_asset_id')
            item = self.env['asset.item'].browse(item_id)
            item.state = 'bad'
            item.disposal_reason = self.disposal_reason
            item.remarks = self.remarks
            item.sold_to = self.sold_to
            main = self.env['asset.item'].search([('serial_number', '=', item.serial_number)])
            picking = self.env['stock.picking.type'].search([('name', '=', 'Peripheral Asset Issuance'),
                                                             ('sequence_code', '=', 'PER/ASS')])
            picking_source = self.env['stock.location'].search([('name', '=', 'IT Inventory')])
            final = self.env['stock.location'].search([('name', '=', 'Scrap')])
            if final:
                stock_picking = self.env['stock.picking'].create({
                    'picking_type_id': picking.id,
                    'location_id': picking_source.id,
                    'location_dest_id': final.id,
                    'origin': 'IT Inventory',
                    'IT_asset_relation': item.id
                })
                for record in item:
                    stock_move = self.env['stock.move'].create({
                        'name': record.product_issued.name,
                        'product_id': record.product_issued.id,
                        'product_uom_qty': 1,
                        'picking_id': stock_picking.id,
                        'product_uom': record.uom_id.id,
                        'location_id': picking_source.id,
                        'location_dest_id': final.id,
                    })
                stock_picking.action_confirm()
        else:
            raise ValidationError('Reason for disposal must be provided')

