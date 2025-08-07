# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, tools, _
from datetime import datetime, timedelta
import math
from odoo.exceptions import ValidationError


class MaterialPurchaseRequisition(models.Model):
    _name = "material.purchase.requisition"
    _rec_name = 'sequence'
    _order = 'sequence desc'
    _description = "Material Purchase Requisition"
    _inherit = ['mail.thread', 'mail.activity.mixin']

    @api.onchange('employee_id')
    def get_emp_data(self):
        if self.employee_id:
            self.destination_location_id = self.employee_id.destination_location_id

    # @api.model
    # def create(self, vals):
    #     vals['sequence'] = self.env['ir.sequence'].next_by_code('material.purchase.requisition') or '/'
    #     return super(MaterialPurchaseRequisition, self).create(vals)

    @api.model
    def default_get(self, flds):
        result = super(MaterialPurchaseRequisition, self).default_get(flds)
        result['requisition_date'] = datetime.now()
        return result

    def confirm_requisition(self):
        self.sequence = self.env['ir.sequence'].next_by_code('material.purchase.requisition')
        if self.service == 'product':
            for requisition in self:
                requisition.write({
                    'state': 'department_approval',
                    'confirmed_by_id': self.env.user.id,
                    'confirmed_date': datetime.now()
                })
                template = self.env.ref('bi_material_purchase_requisitions.mail_template')
                email_body = f'To  {self.hod.name},<br>' \
                             f'Kindly note that a requisition of requisition number- {self.sequence}<br>' \
                             f'raised by {self.employee_id.name} . ' \
                             f' has been sent to you for approval. <br>' \
                             f'Click the link below to approve or reject the request' \
                             f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                             f'view_type=form&amp;model=material.purchase.requisition' \
                             f'<br>Kind regards'
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': self.hod.work_email, 'subject': f'Requisition Approval Request',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
                self.message_post(body=email_body, subject=f'Requisition Approval Request')
        elif self.service == 'maintenance':
            for requisition in self:
                requisition.write({
                    'state': 'department_approval',
                    'confirmed_by_id': self.env.user.id,
                    'confirmed_date': datetime.now()
                })
                template = self.env.ref('bi_material_purchase_requisitions.mail_template')
                email_body = f'To  {self.hod.name},<br>' \
                             f'Kindly note that a Maintenance requisition of requisition number- {self.sequence}<br>' \
                             f'raised by {self.employee_id.name} . ' \
                             f' has been sent to you for approval. <br>' \
                             f'Click the link below to approve or reject the request' \
                             f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                             f'view_type=form&amp;model=material.purchase.requisition' \
                             f'<br>Kind regards'
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': self.hod.work_email, 'subject': f'Requisition Approval Request',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
                self.message_post(body=email_body, subject=f'Requisition Approval Request')
        elif self.service == 'it':
            for requisition in self:
                requisition.write({
                    'state': 'department_approval',
                    'confirmed_by_id': self.env.user.id,
                    'confirmed_date': datetime.now()
                })
                template = self.env.ref('bi_material_purchase_requisitions.mail_template')
                email_body = f'To  {self.hod.name},<br>' \
                             f'Kindly note that a IT requisition of requisition number- {self.sequence}<br>' \
                             f'raised by {self.employee_id.name} . ' \
                             f' has been sent to you for approval. <br>' \
                             f'Click the link below to approve or reject the request' \
                             f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                             f'view_type=form&amp;model=material.purchase.requisition' \
                             f'<br>Kind regards'
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': self.hod.work_email, 'subject': f'Requisition Approval Request',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
                self.message_post(body=email_body, subject=f'Requisition Approval Request')
        elif self.service == 'powder':
            for requisition in self:
                requisition.write({
                    'state': 'department_approval',
                    'confirmed_by_id': self.env.user.id,
                    'confirmed_date': datetime.now()
                })
                template = self.env.ref('bi_material_purchase_requisitions.mail_template')
                email_body = f'To  {self.hod.name},<br>' \
                             f'Kindly note that a Powder Sampling requisition of requisition number- {self.sequence}<br>' \
                             f'raised by {self.employee_id.name} . ' \
                             f' has been sent to you for approval. <br>' \
                             f'Click the link below to approve or reject the request' \
                             f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                             f'view_type=form&amp;model=material.purchase.requisition' \
                             f'<br>Kind regards'
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': self.hod.work_email, 'subject': f'Requisition Approval Request',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
                self.message_post(body=email_body, subject=f'Requisition Approval Request')
        else:
            for requisition in self:
                requisition.write({
                    'state': 'department_approval',
                    'confirmed_by_id': self.env.user.id,
                    'confirmed_date': datetime.now()
                })
                template = self.env.ref('bi_material_purchase_requisitions.mail_template')
                email_body = f'To {self.hod.name} ,<br>' \
                             f'Kindly note that a service requisition has been raised by {self.employee_id.name}. ' \
                             f' The requisition has been sent to you for approval. <br>' \
                             f'Click the link below to approve or reject the request' \
                             f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                             f'view_type=form&amp;model=material.purchase.requisition' \
                             f'<br>Kind regards'
                template.write({'email_from': 'info@neiltd.com',
                                'email_to': self.hod.work_email, 'subject': f'Service Requisition',
                                'body_html': email_body})
                template.send_mail(self.id, force_send=True)
                self.message_post(body=email_body, subject=f'Service Requisition Approval Request')

    def send_hod_reject_email(self):
        template = self.env.ref('bi_material_purchase_requisitions.mail_template')
        email_body = f'To {self.employee_id.name} ,<br>' \
                     f'Kindly note that a you requisition number {self.sequence} ' \
                     f'has been rejected by {self.employee_id.name}. ' \
                     f'Click the link below for more information' \
                     f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=material.purchase.requisition' \
                     f'<br>Kind regards'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.employee_id.work_email, 'subject': f'Requisition Rejected By HOD',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def confirm_requisition_hdo(self):
        for requisition in self:
            self.write({'state': 'approved'})
            print(self.service)
            requisition.write({
                'department_manager_id': self.env.user.id,
                'department_approval_date': datetime.now()
            })

    def cancel_the_requisition(self):
        return {
            'name': 'Cancel Requisition',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'requisition.approval',
            'target': 'new',
            'view_id': self.env.ref('bi_material_purchase_requisitions.action_cancel_requisition').id,
            'context': {
                'requisition_id': self.id,
            },
        }

    def department_approve(self):
        return {
            'name': 'Departmental Approval',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'requisition.approval',
            'target': 'new',
            'view_id': self.env.ref('bi_material_purchase_requisitions.departmental_approval_form').id,
            'context': {
                'requisition_id': self.id,
            },
        }

    def action_cancel(self):
        for requisition in self:
            picking_requisition_ids = self.env['stock.picking'].search([('origin', '=', requisition.sequence)])
            if picking_requisition_ids:
                for req in picking_requisition_ids:
                    req.action_cancel()
                    req.unlink()
            pur_requisition_ids = self.env['purchase.order'].search([('origin', '=', requisition.sequence)])
            if pur_requisition_ids:
                for p_req in pur_requisition_ids:
                    p_req.button_cancel()
                    p_req.unlink()
            requisition.write({'state': 'cancel'})

    def action_received(self):
        domain = [('origin', '=', self.sequence),
                  ('state', 'in', ['draft', 'waiting', 'confirmed', 'assigned'])]

        box = self.env['stock.picking'].search(domain)
        if box:
            raise ValidationError('You can not close a requisition that has pending Pick')
        else:
            for requisition in self:
                requisition.write({
                    'state': 'received',
                    'received_date': datetime.now()
                })

    def action_reject(self):
        for requisition in self:
            picking_requisition_ids = self.env['stock.picking'].search([('origin', '=', requisition.sequence)])
            if picking_requisition_ids:
                for req in picking_requisition_ids:
                    req.action_cancel()
                    req.unlink()
            pur_requisition_ids = self.env['purchase.order'].search([('origin', '=', requisition.sequence)])
            if pur_requisition_ids:
                for p_req in pur_requisition_ids:
                    p_req.button_cancel()
                    p_req.unlink()
            requisition.write({
                'state': 'cancel',
                'rejected_date': datetime.now(),
                'rejected_by': self.env.user.id
            })

    def action_reset_draft(self):
        for requisition in self:
            picking_requisition_ids = self.env['stock.picking'].search([('origin', '=', requisition.sequence)])
            if picking_requisition_ids:
                for req in picking_requisition_ids:
                    req.action_cancel()
                    req.unlink()
            pur_requisition_ids = self.env['purchase.order'].search([('origin', '=', requisition.sequence)])
            if pur_requisition_ids:
                for p_req in pur_requisition_ids:
                    p_req.button_cancel()
                    p_req.unlink()
            requisition.write({
                'state': 'new',
            })

    def action_approve(self):
        for requisition in self:
            requisition.write({
                'state': 'approved',
                'approved_by_id': self.env.user.id,
                'approved_date': datetime.now()
            })

    # -----------My Button For Nelson-------
    def create_a_po_btn(self):
        for source in self:
            for requisition_line in source.requisition_line_ids:
                if requisition_line.requisition_action == 'purchase_order':
                    doc_values = {
                        'product_id': requisition_line.product_id.name,
                        'description': requisition_line.description,
                        'product_ref': requisition_line.product_id.default_code,
                        'arq_no': source.sequence,
                        'approved_by': source.env.user.name,
                        'qty_to_purchase': requisition_line.qty_purchase,
                        'date_request': fields.Date.today(),
                        'requisition_reason': source.reason_for_requisition,
                    }
                    new_change_request = self.env['sourcing.nei'].create(doc_values)
                    template = self.env.ref('bi_material_purchase_requisitions.mail_template')
                    if self.service == 'product':
                        new_change_request.service_is = 'No'
                        email_body = f'To Procurement Manager ,<br>' \
                                     f'Kindly note that stores has raised a sourcing requisition. ' \
                                     f' Please make the sourcing and purchase to avoid inconveniences. <br>' \
                                     f'Click the link below to view the request' \
                                     f'<br>https://odoo.neiltd.com/web#id{new_change_request.id}&amp;' \
                                     f'view_type=form&amp;model=sourcing.nei' \
                                     f'<br>Kind regards'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': 'procurement@neiltd.com', 'subject': f'Procurement Request',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)

                        self.message_post(body=email_body, subject=f'Procurement Request')
                    elif self.service == 'maintenance':
                        new_change_request.service_is = 'No'
                        email_body = f'To Procurement Manager ,<br>' \
                                     f'Kindly note that stores has raised a sourcing requisition. ' \
                                     f' Please make the sourcing and purchase to avoid inconveniences. <br>' \
                                     f'Click the link below to view the request' \
                                     f'<br>https://odoo.neiltd.com/web#id={new_change_request.id}&amp;' \
                                     f'view_type=form&amp;model=sourcing.nei' \
                                     f'<br>Kind regards'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': 'procurement@neiltd.com', 'subject': f'Procurement Request',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)
                    elif self.service == 'maintenance':
                        new_change_request.service_is = 'No'
                        email_body = f'To Procurement Manager ,<br>' \
                                     f'Kindly note that stores has raised a sourcing requisition. ' \
                                     f' Please make the sourcing and purchase to avoid inconveniences. <br>' \
                                     f'Click the link below to view the request' \
                                     f'<br>https://odoo.neiltd.com/web#id={new_change_request.id}&amp;' \
                                     f'view_type=form&amp;model=sourcing.nei' \
                                     f'<br>Kind regards'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': 'procurement@neiltd.com', 'subject': f'Procurement Request',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)

                    else:
                        new_change_request.service_is = 'Yes'
                        template = self.env.ref('bi_material_purchase_requisitions.mail_template')
                        email_body = f'To {self.employee_id.name} ,<br>' \
                                     f'Kindly note that a service requisition you raised has been approved. ' \
                                     f' A sourcing record has been generated. <br>' \
                                     f'Click the link below to view the sourcing record, add vendor,' \
                                     f' and parameters for sourcing.' \
                                     f'<br>https://odoo.neiltd.com/web#id={new_change_request.id}&amp;' \
                                     f'view_type=form&amp;model=sourcing.nei' \
                                     f'<br>Kind regards'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': self.employee_id.work_email, 'subject': f'Service Requisition',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)
                        self.message_post(body=email_body, subject=f'Service Requisition')

    def create_picking_po(self):
        if self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'stores@neiltd.com' or self.env.user.login == 'stores1@neiltd.com' or self.env.user.login == 'stores.npsl@neiltd.com':
            created_pickings = self.env['stock.picking']
            if self.service == 'maintenance':
                self.write({'state': 'pick'})
                picking = self.env['stock.picking.type'].search([('name', '=', 'Maintenance Requisition'),
                                                                 ('sequence_code', '=', 'MAINT/REQ')])
                to_location = self.env['stock.location'].search([('name', '=', 'Maintenance Stock')])
                for requisition_pro in self:
                    stock_picking = self.env['stock.picking'].create({
                        'picking_type_id': picking.id,
                        'location_id': 8,
                        'location_dest_id': to_location.id,
                        'origin': requisition_pro.sequence,
                        'requisition_picking_id': requisition_pro.id,
                    })
                    for line in requisition_pro.requisition_line_ids:
                        # Create stock moves for the items related to this product and person
                        self.env['stock.move'].create({
                            'name': line.product_id.name,
                            'product_id': line.product_id.id,
                            'product_uom_qty': line.qty,
                            'picking_id': stock_picking.id,  # Associate stock move with the created stock picking
                            'product_uom': line.uom_id.id,
                            'location_id': 8,
                            'location_dest_id': to_location.id,
                        })
                    stock_picking.action_confirm()
                    # created_pickings += stock_picking
                for bad in self.requisition_line_ids:
                    if bad.requisition_action == 'purchase_order':
                        bad.purchase_state = 'not'
                    elif bad.requisition_action == 'internal_picking':
                        bad.purchase_state = 'available'
                if any(comp.requisition_action == 'purchase_order' for comp in self.requisition_line_ids):
                    print('Thre is a purchase')
                    self.create_a_po_btn()
                    self.write({'state': 'pending_po'})
                # return created_pickings
            elif self.service == 'it':
                self.state = 'pick'
                picking = self.env['stock.picking.type'].search([('name', '=', 'IT Requisition'),
                                                                 ('sequence_code', '=', 'IT/AREQ')])
                to_location = self.env['stock.location'].search([('name', '=', 'IT Inventory')])
                for requisition_pro in self:
                    stock_picking = self.env['stock.picking'].create({
                        'picking_type_id': picking.id,
                        'location_id': 8,
                        'location_dest_id': to_location.id,
                        'origin': requisition_pro.sequence,
                        'requisition_picking_id': requisition_pro.id,
                    })
                    for line in requisition_pro.requisition_line_ids:
                        # Create stock moves for the items related to this product and person
                        self.env['stock.move'].create({
                            'name': line.product_id.name,
                            'product_id': line.product_id.id,
                            'product_uom_qty': line.qty,
                            'picking_id': stock_picking.id,  # Associate stock move with the created stock picking
                            'product_uom': line.uom_id.id,
                            'location_id': 8,
                            'location_dest_id': to_location.id,
                        })
                    stock_picking.action_confirm()
                    for bad in self.requisition_line_ids:
                        if bad.requisition_action == 'purchase_order':
                            bad.purchase_state = 'not'
                        elif bad.requisition_action == 'internal_picking':
                            bad.purchase_state = 'available'
                    # created_pickings += stock_picking
                if any(comp.requisition_action == 'purchase_order' for comp in self.requisition_line_ids):
                    print('Thre is a purchase')
                    self.create_a_po_btn()
                    self.write({'state': 'pending_po'})
            elif self.service == 'powder':
                self.state = 'pick'
                picking = self.env['stock.picking.type'].search([('name', '=', 'Powder Sampling Requisition'),
                                                                 ('sequence_code', '=', 'PS/AREQ')])
                to_location = self.env['stock.location'].search([('name', '=', 'Sample Powder Raw Material Stock')])
                for requisition_pro in self:
                    stock_picking = self.env['stock.picking'].create({
                        'picking_type_id': picking.id,
                        'location_id': 8,
                        'location_dest_id': to_location.id,
                        'origin': requisition_pro.sequence,
                        'requisition_picking_id': requisition_pro.id,
                    })
                    for line in requisition_pro.requisition_line_ids:
                        # Create stock moves for the items related to this product and person
                        self.env['stock.move'].create({
                            'name': line.product_id.name,
                            'product_id': line.product_id.id,
                            'product_uom_qty': line.qty,
                            'picking_id': stock_picking.id,  # Associate stock move with the created stock picking
                            'product_uom': line.uom_id.id,
                            'location_id': 8,
                            'location_dest_id': to_location.id,
                        })
                    stock_picking.action_confirm()
                    # created_pickings += stock_picking
                for bad in self.requisition_line_ids:
                    if bad.requisition_action == 'purchase_order':
                        bad.purchase_state = 'not'
                    elif bad.requisition_action == 'internal_picking':
                        bad.purchase_state = 'available'
                if any(comp.requisition_action == 'purchase_order' for comp in self.requisition_line_ids):
                    self.create_a_po_btn()
                    self.write({'state': 'pending_po'})

            else:
                if self.create_transfer == 'yes':
                    self.write({'state': 'pick'})
                    for bad in self.requisition_line_ids:
                        if bad.requisition_action == 'purchase_order':
                            bad.purchase_state = 'not'
                        elif bad.requisition_action == 'internal_picking':
                            bad.purchase_state = 'available'
                    for requisition in self:
                        for line in requisition.requisition_line_ids:
                            stock_picking_obj = self.env['stock.picking']
                            stock_move_obj = self.env['stock.move']
                            stock_picking_type_obj = self.env['stock.picking.type']
                            picking_type_id = False

                            if not requisition.use_manual_locations:
                                picking_type_id = requisition.internal_picking_id
                            else:
                                picking_type_id = stock_picking_type_obj.search(
                                    [('code', '=', 'internal'),
                                     ('company_id', '=', requisition.company_id.id or False)],
                                    order="id desc", limit=1)

                                if not picking_type_id:
                                    picking_type_id = requisition.internal_picking_id

                            if line.vendor_id:
                                for vendor in line.vendor_id:

                                    pur_order = stock_picking_obj.search(
                                        [('requisition_picking_id', '=', requisition.id),
                                         ('partner_id', '=', vendor.id)])

                                    if pur_order:
                                        if requisition.use_manual_locations:
                                            pic_line_val = {
                                                'name': line.product_id.name,
                                                'product_id': line.product_id.id,
                                                'product_uom_qty': line.qty,
                                                'picking_id': picking_type_id.id,
                                                'product_uom': line.uom_id.id,
                                                'location_id': requisition.source_location_id.id,
                                                'location_dest_id': requisition.destination_location_id.id,
                                            }
                                        else:
                                            pic_line_val = {
                                                'name': line.product_id.name,
                                                'product_id': line.product_id.id,
                                                'product_uom_qty': line.qty,
                                                'picking_id': picking_type_id.id,
                                                'product_uom': line.uom_id.id,
                                                'location_id': picking_type_id.default_location_src_id.id,
                                                'location_dest_id': picking_type_id.default_location_dest_id.id,
                                            }

                                        stock_move = stock_move_obj.create(pic_line_val)
                                    else:
                                        if requisition.use_manual_locations:
                                            val = {
                                                'partner_id': vendor.id,
                                                'location_id': requisition.source_location_id.id,
                                                'location_dest_id': requisition.destination_location_id.id,
                                                'picking_type_id': picking_type_id.id,
                                                'company_id': requisition.env.user.company_id.id,
                                                'requisition_picking_id': requisition.id,
                                                'origin': requisition.sequence,
                                                'location_id': requisition.source_location_id.id,
                                                'location_dest_id': requisition.destination_location_id.id,
                                            }


                                        else:

                                            val = {
                                                'partner_id': vendor.id,
                                                'location_id': picking_type_id.default_location_src_id.id,
                                                'location_dest_id': picking_type_id.default_location_src_id.id,
                                                'picking_type_id': picking_type_id.id,
                                                'company_id': requisition.env.user.company_id.id,
                                                'requisition_picking_id': requisition.id,
                                                'location_id': picking_type_id.default_location_src_id.id or vendor.property_stock_supplier.id,
                                                'location_dest_id': picking_type_id.default_location_dest_id.id,
                                                'origin': requisition.sequence
                                            }

                                        stock_picking = stock_picking_obj.create(val)
                                        if requisition.use_manual_locations:
                                            pic_line_val = {
                                                'partner_id': vendor.id,
                                                'name': line.product_id.name,
                                                'product_id': line.product_id.id,
                                                'product_uom_qty': line.qty,
                                                'product_uom': line.uom_id.id,
                                                'location_id': requisition.source_location_id.id,
                                                'location_dest_id': requisition.destination_location_id.id,
                                                'picking_id': stock_picking.id,
                                                'origin': requisition.sequence

                                            }
                                        else:
                                            pic_line_val = {
                                                'partner_id': vendor.id,
                                                'name': line.product_id.name,
                                                'product_id': line.product_id.id,
                                                'product_uom_qty': line.qty,
                                                'product_uom': line.uom_id.id,
                                                'location_id': picking_type_id.default_location_src_id.id or vendor.property_stock_supplier.id,
                                                'location_dest_id': picking_type_id.default_location_dest_id.id,
                                                'picking_id': stock_picking.id,
                                                'origin': requisition.sequence

                                            }
                                        stock_move = stock_move_obj.create(pic_line_val)
                            else:
                                pur_order = stock_picking_obj.search([('requisition_picking_id', '=', requisition.id)])

                                if pur_order:
                                    if requisition.use_manual_locations:
                                        pic_line_val = {
                                            'name': line.product_id.name,
                                            'product_id': line.product_id.id,
                                            'product_uom_qty': line.qty,
                                            'picking_id': stock_picking.id,
                                            'product_uom': line.uom_id.id,
                                            'location_id': self.internal_picking_id.default_location_src_id.id,
                                            'location_dest_id': self.internal_picking_id.default_location_dest_id.id,
                                        }
                                    else:
                                        location = self.env['stock.location'].search([('usage', '=', 'supplier')],
                                                                                     limit=1)
                                        pic_line_val = {
                                            'name': line.product_id.name,
                                            'product_id': line.product_id.id,
                                            'product_uom_qty': line.qty,
                                            'picking_id': stock_picking.id,
                                            'product_uom': line.uom_id.id,
                                            'location_id': self.internal_picking_id.default_location_src_id.id,
                                            'location_dest_id': self.internal_picking_id.default_location_dest_id.id,
                                        }

                                    stock_move = stock_move_obj.create(pic_line_val)
                                else:
                                    if requisition.use_manual_locations:

                                        val = {
                                            'location_id': self.internal_picking_id.default_location_src_id.id,
                                            'location_dest_id': self.internal_picking_id.default_location_dest_id.id,
                                            'picking_type_id': picking_type_id.id,
                                            'company_id': requisition.env.user.company_id.id,
                                            'requisition_picking_id': requisition.id,
                                            'origin': requisition.sequence,
                                        }
                                    else:

                                        location = self.env['stock.location'].search([('usage', '=', 'supplier')],
                                                                                     limit=1)
                                        val = {
                                            'location_id': self.internal_picking_id.default_location_src_id.id,
                                            'picking_type_id': picking_type_id.id,
                                            'company_id': requisition.env.user.company_id.id,
                                            'requisition_picking_id': requisition.id,
                                            'origin': requisition.sequence,
                                            'location_dest_id': self.internal_picking_id.default_location_dest_id.id,
                                        }

                                    stock_picking = stock_picking_obj.create(val)
                                    if requisition.use_manual_locations:
                                        pic_line_val = {
                                            'name': line.product_id.name,
                                            'product_id': line.product_id.id,
                                            'product_uom_qty': line.qty,
                                            'product_uom': line.uom_id.id,
                                            'location_id': self.internal_picking_id.default_location_src_id.id,
                                            'location_dest_id': self.internal_picking_id.default_location_dest_id.id,
                                            'picking_id': stock_picking.id,
                                            'origin': requisition.sequence

                                        }
                                    else:
                                        location = self.env['stock.location'].search([('usage', '=', 'supplier')],
                                                                                     limit=1)
                                        pic_line_val = {
                                            'name': line.product_id.name,
                                            'product_id': line.product_id.id,
                                            'product_uom_qty': line.qty,
                                            'product_uom': line.uom_id.id,
                                            'location_id': self.internal_picking_id.default_location_src_id.id,
                                            'location_dest_id': self.internal_picking_id.default_location_dest_id.id,
                                            'picking_id': stock_picking.id,
                                            'origin': requisition.sequence

                                        }
                                    stock_move = stock_move_obj.create(pic_line_val)
                        stock_picking.action_confirm()
                        if any(comp.requisition_action == 'purchase_order' for comp in self.requisition_line_ids):
                            self.create_a_po_btn()
                            self.state = 'pending_po'
                            self.write({'state': 'pending_po'})

                else:
                    self.create_a_po_btn()
                    self.write({'state': 'pending_po'})

        else:
            raise ValidationError('You are not allowed to create picking.')

    def update_state_manually(self):
        if any(comp.purchase_state == 'not' for comp in self.requisition_line_ids):
            print('Not all product requested are purchased')
        else:
            self.write({'state': 'pick'})

    def update_state_pro(self):
        self.write({'state': 'pick'})

    def _get_internal_picking_count(self):
        for picking in self:
            picking_ids = self.env['stock.picking'].search([('requisition_picking_id', '=', picking.id)])
            picking.internal_picking_count = len(picking_ids)

    def send_email(self):
        self.email_to_employee()
        template = self.env.ref('bi_material_purchase_requisitions.mail_template')
        email_body = f'To Stores ,<br>' \
                     f'Kindly note that a requisition request  of requisition number {self.sequence} ' \
                     f'has has been sent to you for issuance.<br> ' \
                     f'Click the link below to view the request' \
                     f'<br>https://odoo.neiltd.com/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=material.purchase.requisition' \
                     f'<br>Kind regards'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': 'stores@neiltd.com, stores1@neiltd.com', 'subject': f'Requisition Request',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def email_to_employee(self):
        template = self.env.ref('bi_material_purchase_requisitions.mail_template')
        email_body = f'To {self.employee_id.name} ,<br>' \
                     f'Kindly note that your requisition request number {self.sequence} ' \
                     f'has has been approved by HOD and is now sent to stores. ' \
                     f'Kindly note that the stores requisition picking times are from <b>9:00am - 10:00am</b> and ' \
                     f'<b>2:00pm - 3:00pm</b>.<br> ' \
                     f'Kindly pick up the materials within the stated times.' \
                     f'<br>Kind regards'
        template.write({'email_from': 'info@neiltd.com',
                        'email_to': self.employee_id.work_email, 'subject': f'Requisition Approved',
                        'body_html': email_body})
        template.send_mail(self.id, force_send=True)

    def internal_picking_button(self):
        self.ensure_one()
        return {
            'name': 'Internal Picking',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'stock.picking',
            'domain': [('requisition_picking_id', '=', self.id)],
        }

    def _get_purchase_order_count(self):
        for po in self:
            po_ids = self.env['purchase.order'].search([('requisition_po_id', '=', po.id)])
            po.purchase_order_count = len(po_ids)

    def purchase_order_button(self):
        self.ensure_one()
        return {
            'name': 'Purchase Order',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'purchase.order',
            'domain': [('requisition_po_id', '=', self.id)],
        }

    @api.model
    def _default_picking_type(self):
        type_obj = self.env['stock.picking.type']
        company_id = self.env.context.get('company_id') or self.env.user.company_id.id
        types = type_obj.search([('code', '=', 'incoming'), ('warehouse_id.company_id', '=', company_id)])
        if not types:
            types = type_obj.search([('code', '=', 'incoming'), ('warehouse_id', '=', False)])
        return types[:1]

    @api.model
    def _default_picking_internal_type(self):
        type_obj = self.env['stock.picking.type']
        company_id = self.env.context.get('company_id') or self.env.user.company_id.id
        types = type_obj.search([('code', '=', 'internal'), ('sequence_code', '=', "EMPERQ")])
        if not types:
            types = type_obj.search([('code', '=', 'incoming'), ('warehouse_id', '=', False)])
        return types[:1]

    def update_requisition(self):
        note = self.env['material.purchase.requisition'].search([('state', '=', 'pending_po')])
        for notes in note:
            bee = notes.requisition_line_ids.search([('purchase_state', '=', 'not')])
            if bee:
                pass
            else:
                notes.state = 'po_created'

    @api.model
    @api.onchange('employee_id')
    def source_type(self):
        if self.company_id.display_name == 'NATIONWIDE ELECTRICAL INDUSTRIES LTD.':
            type_obj = self.env['stock.location']
            type_record = type_obj.search([('name', '=', 'Employees Requisition'), ('usage', '=', 'internal')], limit=1)
            self.destinations = type_record
        elif self.company_id.display_name == 'NATIONWIDE POWER SYSTEMS LTD.':
            type_obj = self.env['stock.location']
            type_record = type_obj.search([('name', '=', 'NPSL Employee'), ('usage', '=', 'internal')], limit=1)
            self.destinations = type_record
        else:
            type_obj = self.env['stock.location']
            type_record = type_obj.search([('name', '=', 'Employees Requisition'), ('usage', '=', 'internal')], limit=1)
            self.destinations = type_record

    def revert_sent_to_stores(self):
        self.write({'state': 'approved'})

    @api.depends('service')
    @api.onchange('service')
    def check_acceptable(self):
        if self.service == 'service' and self.env.user.login == 'hr@neiltd.com' or self.env.user.login == 'admin@neiltd.com' or self.env.user.login == 'info@neiltd.com' or self.env.user.login == 'rakhi@neiltd.com':
            print('Accepted')
        elif self.service == 'it' and self.env.user.login == 'info@neiltd.com':
            print('Accepted')
        elif self.service == 'maintenance' and self.env.user.login == 'maintenance@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            print('Accepted')
        elif self.service == 'powder' and self.env.user.login == 'pc2@neiltd.com' or self.env.user.login == 'info@neiltd.com':
            print('Accepted')
        elif self.service == 'product':
            print('Accepted')
        else:
            raise ValidationError('This action is not allowed for you')


    sequence = fields.Char(string='Sequence', readonly=True, copy=False)
    approval_comments = fields.Text('Approval Comments', readonly=True)
    employee_id = fields.Many2one('hr.employee', string="Employee", required=True)
    hod = fields.Many2one('hr.employee', string='HOD', related='employee_id.parent_id')
    department_id = fields.Many2one('hr.department', string="Department", required=True,
                                    related='employee_id.department_id')
    requisition_responsible_id = fields.Many2one('res.users', string="Requisition Responsible")
    requisition_date = fields.Date(string="Requisition Date", required=True)
    received_date = fields.Date(string="Received Date", readonly=True)
    requisition_deadline_date = fields.Date(string="Requisition Deadline")
    service = fields.Selection([('product', 'Product'), ('service', 'Service'), ('maintenance', 'Maintenance'),
                                ('it', 'IT'), ('powder', 'Powder Sample Requisition')],
                               default='product',
                               string='Requisition Type', required=True)
    state = fields.Selection([
        ('new', 'New'),
        ('department_approval', 'Pending HOD Approval'),
        ('approved', 'Sent To Stores'),
        ('pending_po', 'Pending Sourcing'),
        ('po_created', 'Purchase Order Created'),
        ('pick', 'To Pick'),
        ('received', 'Closed'),
        ('cancel', 'Cancel')], string='Stage', default="new", tracking=True)
    cancel = fields.Text(string='Cancel Reason', tracking=True)
    requisition_line_ids = fields.One2many('requisition.line', 'requisition_id', string="Requisition Line ID")
    confirmed_by_id = fields.Many2one('res.users', string="Confirmed By", copy=False)
    department_manager_id = fields.Many2one('res.users', string="Department Manager", copy=False)
    approved_by_id = fields.Many2one('res.users', string="Approved By", copy=False)
    rejected_by = fields.Many2one('res.users', string="Rejected By", copy=False)
    confirmed_date = fields.Date(string="Confirmed Date", readonly=True, copy=False)
    department_approval_date = fields.Date(string="Department Approval Date", readonly=True, copy=False)
    approved_date = fields.Date(string="Approved Date", readonly=True, copy=False)
    rejected_date = fields.Date(string="Rejected Date", readonly=True, copy=False)
    reason_for_requisition = fields.Text(string="Reason For Requisition", required=True)
    source_location_id = fields.Many2one('stock.location', string="Source Location")
    destination_location_id = fields.Many2one('stock.location', 'source',
                                              default=lambda self: self.source_type())
    internal_picking_id = fields.Many2one('stock.picking.type', string="Internal Picking Type",
                                          default=lambda self: self._default_picking_internal_type())
    internal_picking_count = fields.Integer('Internal Picking Count', compute='_get_internal_picking_count')
    purchase_order_count = fields.Integer('Purchase Order', compute='_get_purchase_order_count')
    company_id = fields.Many2one('res.company', string="Company", required=True, default=lambda self: self.env.company)
    picking_type_id = fields.Many2one('stock.picking.type', 'Purchase Operation Type', required=True,
                                      default=lambda self: self._default_picking_type())
    use_manual_locations = fields.Boolean(string="Select Manual Locations")
    destinations = fields.Many2one('stock.location', 'Destination Location')
    create_transfer = fields.Selection([('yes', 'Standard Requisition'), ('no', 'Stock Requisition')], default='yes',
                                       string='Requisition Category')


class RequisitionLine(models.Model):
    _name = "requisition.line"
    _description = "Requisition Line"

    @api.onchange('product_id')
    def onchange_product_id(self):
        res = {}
        if not self.product_id:
            return res
        self.uom_id = self.product_id.uom_id.id
        self.description = self.product_id.name

    product_id = fields.Many2one('product.product', string="Product")
    description = fields.Text(string="Description")
    qty = fields.Float(string="Quantity", default=1.0)
    uom_id = fields.Many2one('uom.uom', string="Unit Of Measure")
    requisition_id = fields.Many2one('material.purchase.requisition', string="Requisition Line")
    requisition_action = fields.Selection([('purchase_order', 'Purchase Order'),
                                           ('internal_picking', 'Internal Picking')],
                                          string="Requisition Action", default='internal_picking')
    vendor_id = fields.Many2many('res.partner', string="Vendors")
    purchase_state = fields.Selection([('not', 'Pending Purchase'), ('available', 'Available'),
                                       ('purchased', 'Purchased'), ('canceled', 'Canceled')], string='Purchase State')
    purchase_source = fields.Selection([('local', 'Local'), ('import', 'Import')], string='Purchase Source',
                                       default='local')
    x_studio_available_quantity = fields.Float(string='Available Quantity', related='product_id.free_qty')
    x_studio_company = fields.Char(string='Company', related='product_id.company_id.display_name')
    product_forecast = fields.Float(string='Forecasted Quantity', related='product_id.virtual_available')
    qty_purchase = fields.Float(string='Qty to purchase', compute='_compute_qty_purchase',
                                inverse='_inverse_qty_purchase', store=True)

    @api.depends('qty')
    def _compute_qty_purchase(self):
        for record in self:
            record.qty_purchase = record.qty

    def _inverse_qty_purchase(self):
        for record in self:
            record.qty = record.qty_purchase

    @api.depends('product_id', 'product_forecast', 'qty')
    @api.onchange('qty', 'product_id')
    def action_check(self):
        if self.qty > self.product_forecast and self.product_forecast:
            self.requisition_action = 'purchase_order'
        elif self.qty <= self.product_forecast:
            self.requisition_action = 'internal_picking'
        else:
            self.requisition_action = 'internal_picking'


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    requisition_picking_id = fields.Many2one('material.purchase.requisition', string="Purchase Requisition")


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    requisition_po_id = fields.Many2one('material.purchase.requisition', string="Purchase Requisition")
    arq_number = fields.Many2many('material.purchase.requisition', string='AREQ Number'
                                  , domain="[('state', '=', 'pending_po')]")

    def button_confirm(self):
        for order in self:
            if order.state not in ['draft', 'sent']:
                continue
            order._add_supplier_to_product()
            # Deal with double validation process
            if order._approval_allowed():
                order.button_approve()
            else:
                order.write({'state': 'to approve'})
            if order.partner_id not in order.message_partner_ids:
                order.message_subscribe([order.partner_id.id])
                print('Add them here')
                for box in self.arq_number:
                    cat = self.env['material.purchase.requisition'].search([('sequence', '=', box.sequence)])
                    for item in cat:
                        for pet in self.order_line:
                            pen = item.requisition_line_ids.search(
                                [('product_id.name', '=', pet.product_id.name),
                                 ('requisition_id', '=', box.id)])
                            pen.purchase_state = 'purchased'
                    box.update_state_manually()



class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    destination_location_id = fields.Many2one('stock.location', string="Destination Location",
                                              groups="hr.group_hr_manager")


class HrDepartment(models.Model):
    _inherit = 'hr.department'

    destination_location_id = fields.Many2one('stock.location', string="Destination Location")
