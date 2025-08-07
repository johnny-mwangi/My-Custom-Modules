# -*- coding: utf-8 -*-
# Email: sales@creyox.com

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class MrpWorkOrder(models.Model):
    _inherit = 'mrp.workorder'

    qty_production_duplicate = fields.Float(string="Quantity", compute="_compute_production_qty")

    @api.depends('production_id')
    def _compute_production_qty(self):
        for record in self:
            if record.production_id and record.production_id.move_raw_ids:
                record.qty_production_duplicate = int(min(
                    record.production_id.move_raw_ids.mapped(
                        lambda move: move.min_qty_from_com or 0)))
            else:
                record.qty_production_duplicate = record.production_id.qty_producing \
                if record.production_id else 0

    # @api.constrains('qty_producing')
    # def check_qty_producing_value(self):
    #     for rec in self:
    #         print("check_qty_producing_value>>>>>>>> is call",rec.production_id.qty_producing,rec.qty_production_duplicate,rec.qty_producing)
    #         if rec.production_id and rec.production_id.qty_producing > rec.qty_producing:
    #             raise ValidationError(_('qty not suitable >>>>>'))

    def button_start(self):
        # res = super(MrpWorkOrder, self).button_start()
        if self.company_id.name == 'NATIONWIDE ELECTRICAL INDUSTRIES LTD.':
            for record in self:
                if self.user_has_groups("shvm_restrict_workorder.group_restrict_wo"):
                    if record.env.context.get('is_warning_send'):
                        if record.production_id.components_availability != 'Available':
                            if any(record.production_id.move_raw_ids.filtered(
                                lambda x: x.min_qty_from_com <= 1)):
                                for rec in record.production_id.move_raw_ids.filtered(
                                    lambda x: x.min_qty_from_com <= 1):
                                    raise ValidationError(_(
                                        '"%s"  are not available!',rec.product_id.name))
                            else:
                                record.production_id.qty_producing = int(min(
                                    record.production_id.move_raw_ids.mapped(
                                        lambda move: move.min_qty_from_com or 0)))
                                record.qty_producing = int(min(
                                    record.production_id.move_raw_ids.mapped(
                                        lambda move: move.min_qty_from_com or 0)))
                                record.production_id._onchange_producing()
                    else:
                        if int(min(
                            record.production_id.move_raw_ids.mapped(
                                lambda move: move.min_qty_from_com or 0))) == record.production_id.product_qty:
                            return {
                                'type': 'ir.actions.act_window',
                                'name': _('Confirmation'),
                                'view_mode': 'form',
                                'view_id': self.env.ref('shvm_restrict_workorder.wo_confirmation_form_view').id,
                                'res_model': 'wo.confirmation',
                                'context': {'default_message': 'Are you sure you want to start Work Order?'},
                                'target': 'new',
                            }
                        else:
                            return {
                                'type': 'ir.actions.act_window',
                                'name': _('Confirmation'),
                                'view_mode': 'form',
                                'view_id': self.env.ref('shvm_restrict_workorder.wo_confirmation_form_view').id,
                                'res_model': 'wo.confirmation',
                                'context': {'default_message': 'Are you sure you want to start Work Order without component?'},
                                'target': 'new',
                            }
                elif record.production_id.components_availability != 'Available' \
                and self.user_has_groups("shvm_restrict_workorder.group_confirmation_wo") \
                and not record.env.context.get('skip_component_status'):
                    return {
                        'type': 'ir.actions.act_window',
                        'name': _('Confirmation'),
                        'view_mode': 'form',
                        'view_id': self.env.ref('shvm_restrict_workorder.wo_confirmation_form_view').id,
                        'res_model': 'wo.confirmation',
                        'context': {'default_message': 'Are you sure you want to start Work Order without component?'},
                        'target': 'new',
                    }
                elif record.production_id.components_availability != 'Available' \
                and self.user_has_groups("shvm_restrict_workorder.group_confirmation_wo") \
                and record.env.context.get('skip_component_status'):
                    return super(MrpWorkOrder, self).button_start()
            return super(MrpWorkOrder, self).button_start()
        else:
            for record in self:
                if self.user_has_groups("shvm_restrict_workorder.group_restrict_wo"):
                    if record.env.context.get('is_warning_send'):
                        if record.production_id.components_availability != 'Available':
                            if any(record.production_id.move_raw_ids.filtered(
                                    lambda x: x.min_qty_from_com <= 1)):
                                for rec in record.production_id.move_raw_ids.filtered(
                                        lambda x: x.min_qty_from_com <= 1):
                                    print('There might be less products')
                            else:
                                record.production_id.qty_producing = int(min(
                                    record.production_id.move_raw_ids.mapped(
                                        lambda move: move.min_qty_from_com or 0)))
                                record.qty_producing = int(min(
                                    record.production_id.move_raw_ids.mapped(
                                        lambda move: move.min_qty_from_com or 0)))
                                record.production_id._onchange_producing()
                    else:
                        if int(min(
                                record.production_id.move_raw_ids.mapped(
                                    lambda move: move.min_qty_from_com or 0))) == record.production_id.product_qty:
                            return {
                                'type': 'ir.actions.act_window',
                                'name': _('Confirmation'),
                                'view_mode': 'form',
                                'view_id': self.env.ref('shvm_restrict_workorder.wo_confirmation_form_view').id,
                                'res_model': 'wo.confirmation',
                                'context': {'default_message': 'Are you sure you want to start Work Order?'},
                                'target': 'new',
                            }
                        else:
                            return {
                                'type': 'ir.actions.act_window',
                                'name': _('Confirmation'),
                                'view_mode': 'form',
                                'view_id': self.env.ref('shvm_restrict_workorder.wo_confirmation_form_view').id,
                                'res_model': 'wo.confirmation',
                                'context': {
                                    'default_message': 'Are you sure you want to start Work Order without component?'},
                                'target': 'new',
                            }
                elif record.production_id.components_availability != 'Available' \
                        and self.user_has_groups("shvm_restrict_workorder.group_confirmation_wo") \
                        and not record.env.context.get('skip_component_status'):
                    return {
                        'type': 'ir.actions.act_window',
                        'name': _('Confirmation'),
                        'view_mode': 'form',
                        'view_id': self.env.ref('shvm_restrict_workorder.wo_confirmation_form_view').id,
                        'res_model': 'wo.confirmation',
                        'context': {'default_message': 'Are you sure you want to start Work Order without component?'},
                        'target': 'new',
                    }
                elif record.production_id.components_availability != 'Available' \
                        and self.user_has_groups("shvm_restrict_workorder.group_confirmation_wo") \
                        and record.env.context.get('skip_component_status'):
                    return super(MrpWorkOrder, self).button_start()
            return super(MrpWorkOrder, self).button_start()

    def do_finish(self):
        if self.company_id.name == 'NATIONWIDE ELECTRICAL INDUSTRIES LTD.':
            # if self.production_id.backorder_sequence > 1:
            #     for record in self.production_id.move_raw_ids:
            #         if record.product_id.virtual_available <= 0.0:
            #             raise ValidationError(_('"%s"  are not available!', record.product_id.name))
            # res = super(MrpWorkOrder, self).do_finish()
            for record in self:
                if record.production_id and record.production_id.move_raw_ids:
                    qty_to_do = int(min(record.production_id.move_raw_ids.mapped(
                        lambda move: move.min_qty_from_com or 0)))
                    if qty_to_do < record.qty_producing:
                        raise ValidationError(_('You cannot put more quantity then initial demand'))
                    if record.qty_producing != int(record.qty_producing):
                        raise ValidationError(_('Due to rounding you need to put only Numerical value to produce'))
            return super(MrpWorkOrder, self).do_finish()
        else:
            for record in self:
                if record.production_id and record.production_id.move_raw_ids:
                    qty_to_do = int(min(record.production_id.move_raw_ids.mapped(
                        lambda move: move.min_qty_from_com or 0)))
                    if qty_to_do < record.qty_producing:
                        print('You cannot put more quantity then initial demand')
                    if record.qty_producing != int(record.qty_producing):
                        print('Due to rounding you need to put only Numerical value to produce')
            return super(MrpWorkOrder, self).do_finish()


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    def button_mark_done(self):
        if self.company_id.name == 'NATIONWIDE ELECTRICAL INDUSTRIES LTD.':
            for record in self:
                if any(record.move_raw_ids.filtered(lambda x: x.min_qty_from_com == 0.00)):
                    for rec in record.move_raw_ids.filtered(lambda x: x.min_qty_from_com == 0.00):
                        raise ValidationError(_('"%s"  are not available!',rec.product_id.name))
                if record and record.move_raw_ids:
                    qty_to_do = int(min(record.move_raw_ids.mapped(lambda move: move.min_qty_from_com or 0)))
                    if qty_to_do < record.qty_producing:
                        raise ValidationError(_('You cannot put more quantity then initial demand'))
                    if record.qty_producing != int(record.qty_producing):
                        raise ValidationError(_('Due to rounding you need to put only Numerical value to produce'))
                if any(record.move_raw_ids.filtered(lambda x: x.product_id.virtual_available <= 0.0)) and \
                record.state == 'progress':
                    for rec in record.move_raw_ids.filtered(lambda x: x.product_id.virtual_available <= 0.0):
                        raise ValidationError(_('"%s"  are not available!', rec.product_id.name))
            return super(MrpProduction, self).button_mark_done()
        else:
            self._button_mark_done_sanity_checks()

            if not self.env.context.get('button_mark_done_production_ids'):
                self = self.with_context(button_mark_done_production_ids=self.ids)
            res = self._pre_button_mark_done()
            if res is not True:
                return res

            if self.env.context.get('mo_ids_to_backorder'):
                productions_to_backorder = self.browse(self.env.context['mo_ids_to_backorder'])
                productions_not_to_backorder = self - productions_to_backorder
                close_mo = False
            else:
                productions_not_to_backorder = self
                productions_to_backorder = self.env['mrp.production']
                close_mo = True

            self.workorder_ids.button_finish()

            backorders = productions_to_backorder._generate_backorder_productions(close_mo=close_mo)
            productions_not_to_backorder._post_inventory(cancel_backorder=True)
            productions_to_backorder._post_inventory(cancel_backorder=True)

            # if completed products make other confirmed/partially_available moves available, assign them
            done_move_finished_ids = (
                        productions_to_backorder.move_finished_ids | productions_not_to_backorder.move_finished_ids).filtered(
                lambda m: m.state == 'done')
            done_move_finished_ids._trigger_assign()

            # Moves without quantity done are not posted => set them as done instead of canceling. In
            # case the user edits the MO later on and sets some consumed quantity on those, we do not
            # want the move lines to be canceled.
            (productions_not_to_backorder.move_raw_ids | productions_not_to_backorder.move_finished_ids).filtered(
                lambda x: x.state not in ('done', 'cancel')).write({
                'state': 'done',
                'product_uom_qty': 0.0,
            })

            for production in self:
                production.write({
                    'date_finished': fields.Datetime.now(),
                    'product_qty': production.qty_produced,
                    'priority': '0',
                    'is_locked': True,
                })

            for workorder in self.workorder_ids.filtered(lambda w: w.state not in ('done', 'cancel')):
                workorder.duration_expected = workorder._get_duration_expected()

            if not backorders:
                if self.env.context.get('from_workorder'):
                    return {
                        'type': 'ir.actions.act_window',
                        'res_model': 'mrp.production',
                        'views': [[self.env.ref('mrp.mrp_production_form_view').id, 'form']],
                        'res_id': self.id,
                        'target': 'main',
                    }
                return True
            context = self.env.context.copy()
            context = {k: v for k, v in context.items() if not k.startswith('default_')}
            for k, v in context.items():
                if k.startswith('skip_'):
                    context[k] = False
            action = {
                'res_model': 'mrp.production',
                'type': 'ir.actions.act_window',
                'context': dict(context, mo_ids_to_backorder=None, button_mark_done_production_ids=None)
            }
            if len(backorders) == 1:
                action.update({
                    'view_mode': 'form',
                    'res_id': backorders[0].id,
                })
            else:
                action.update({
                    'name': _("Backorder MO"),
                    'domain': [('id', 'in', backorders.ids)],
                    'view_mode': 'tree,form',
                })
            return action


