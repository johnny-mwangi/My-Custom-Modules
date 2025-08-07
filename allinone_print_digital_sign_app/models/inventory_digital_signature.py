# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError

class ResConfigSettings(models.TransientModel):
	_inherit = 'res.config.settings'

	is_sign_inventory = fields.Boolean(string="Allow Digital Signature for Inventory")
	is_confirm_sign_inventory = fields.Boolean(string="Required Signature on Validate Inventory")
	sign_applicable_inside = fields.Selection([
		('picking', 'Picking Operation'),
		('delivery', 'Delivery Slip'),
		('both', 'Both'),
		], string="Allow Signature for")

	@api.model
	def get_values(self):
		res = super(ResConfigSettings, self).get_values()
		res.update(
			is_sign_inventory=(self.env['ir.config_parameter'].sudo().get_param('digital_signature.is_sign_inventory')),
			is_confirm_sign_inventory=(self.env['ir.config_parameter'].sudo().get_param('digital_signature.is_confirm_sign_inventory')),
			sign_applicable_inside=(self.env['ir.config_parameter'].sudo().get_param('digital_signature.sign_applicable_inside')),
		)
		return res
	
	def set_values(self):
		super(ResConfigSettings, self).set_values()
		self.env['ir.config_parameter'].sudo().set_param('digital_signature.is_sign_inventory',self.is_sign_inventory),
		self.env['ir.config_parameter'].sudo().set_param('digital_signature.is_confirm_sign_inventory',self.is_confirm_sign_inventory),
		self.env['ir.config_parameter'].sudo().set_param('digital_signature.sign_applicable_inside',self.sign_applicable_inside),


class StockPicking(models.Model):
	_inherit = "stock.picking"

	receiver = fields.Char(string='Receiver')
	mobile = fields.Char(string='Mobile Number')
	id_number = fields.Char(string='ID Number')
	number_plate = fields.Char(string='Car Number Plate')

	@api.model
	def _digital_sign_inventory(self):
		is_sign_inventory = (self.env['ir.config_parameter'].sudo().get_param('digital_signature.is_sign_inventory'))
		return is_sign_inventory

	@api.model
	def _confirm_sign_inventory(self):
		is_confirm_sign_inventory = (self.env['ir.config_parameter'].sudo().get_param('digital_signature.is_confirm_sign_inventory'))
		return is_confirm_sign_inventory

	@api.model
	def _sign_applicable_inside(self):
		sign_applicable_inside = (self.env['ir.config_parameter'].sudo().get_param('digital_signature.sign_applicable_inside'))
		return sign_applicable_inside

	digital_signature = fields.Binary(string="Signature1")
	second_sign = fields.Binary(string="Signature2")
	sign_inventory_compute = fields.Text(default=_digital_sign_inventory)
	confirm_sign_inventory_compute = fields.Text(default=_confirm_sign_inventory)
	sign_applicable_inside = fields.Text(default=_sign_applicable_inside)

	def button_validate(self):
		if self.confirm_sign_inventory_compute and self.digital_signature == False:
			raise UserError(_('Please add Stores Signature for Validate Inventory Operation...!'))
		elif self.confirm_sign_inventory_compute and self.second_sign == False:
			raise UserError(_('Please add Client Signature for Validate Inventory Operation...!'))
		res = super(StockPicking,self).button_validate()
		return res

