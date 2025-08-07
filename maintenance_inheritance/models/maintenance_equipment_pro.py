from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


# ---------------------------------------------------------------
#             Equipment model to accommodate maintenance frequency and date
# ----------------------------------------------------------------

class EquipmentUpdate(models.Model):
    _inherit = 'maintenance.equipment'
    _description = 'Maintenance Equipment Updated Model'

    frequency = fields.Many2many('frequency.model', string='Maintenance Frequency')
    next_maintenance_date = fields.Datetime(string='Next Maintenance Date')
    cron_update = fields.One2many('cron.log', 'preventive_id', string='Cron Update')
    location = fields.Selection([('new', 'New'), ('created', 'Created')], default='new', string='Location Status')

    def create_equipment_location(self):
        parent = self.env['stock.location'].search([('name', '=', 'Maintenance'), ('usage', '=', 'view')])
        self.env['stock.location'].create({
            'location_id': parent.id,
            'name': self.name,
            'usage': 'internal',
            'scrap_location': False,
            'return_location': False,
        })
        self.location = 'created'

    def generate_a_preventive_maintenance_record(self):
        maintenance_pro = self.env['maintenance.equipment'].search([('frequency', '!=', False)])
        state = self.env['maintenance.stage'].search([('name', '=', 'New')])
        for each in maintenance_pro:
            available_quiz = self.env['assessment.questions'].search([('name', '=', each.name),
                                                                      ('next_maintenance_date', '<=',
                                                                       (fields.Datetime.now() + timedelta(days=3)))])
            for each_item in available_quiz:
                if each_item.frequency.name == 'Annually':
                    existing = self.env['maintenance.request'].search([('stage_id', '=', state.id),
                                                                       ('equipment_id', '=', each.id),
                                                                       ('frequency.name', '=', 'Annually')])
                    if existing:
                        pass
                    else:
                        f_id = self.env['frequency.model'].search([('name', '=', 'Annually')])
                        maintenance = self.env['maintenance.request'].create({
                            'name': 'Machine Preventive Maintenance',
                            'frequency': f_id.id,
                            'maintenance_type': 'preventive',
                            'equipment_id': each_item.asset_name.id,
                            'stage_id': state.id,
                            'maintenance_date': fields.Datetime.now() + timedelta(days=3),
                        })
                        template = self.env.ref('maintenance_inheritance.mail_template_maintenance')
                        email_body = f'To Maintenance & Production Team,<br>' \
                                     f'Kindly note that {each_item.asset_name.name} has an upcoming preventive ' \
                                     f'maintenance. The deadline for maintenance is set to be on' \
                                     f' {each_item.next_maintenance_date}.<br>' \
                                     f'Please make prepare for the maintenance to avoid any inconveniences.<br>' \
                                     f'Click the link below to submit preventive maintenance report<br>' \
                                     f'https://odoo.neiltd.com/web#id={maintenance.id}&amp;view_type=form&amp;model=maintenance.request' \
                                     f'<br>Kind regards' \
                                     f'<br>'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': 'cnc@neiltd.com, pm@neiltd.com, maintenance@neiltd.com',
                                        'subject': f'Annual {each_item.asset_name.name} Preventive Maintenance',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)
                elif each_item.frequency.name == 'Semi Annually':
                    existing = self.env['maintenance.request'].search([('stage_id', '=', state.id),
                                                                       ('equipment_id', '=', each.id),
                                                                       ('frequency.name', '=', 'Semi Annually')])
                    if existing:
                        pass
                    else:
                        f_id = self.env['frequency.model'].search([('name', '=', 'Semi Annually')])
                        maintenance = self.env['maintenance.request'].create({
                            'name': 'Machine Preventive Maintenance',
                            'frequency': f_id.id,
                            'maintenance_type': 'preventive',
                            'equipment_id': each_item.asset_name.id,
                            'stage_id': state.id,
                            'maintenance_date': fields.Datetime.now() + timedelta(days=3),
                        })
                        template = self.env.ref('maintenance_inheritance.mail_template_maintenance')
                        email_body = f'To Maintenance & Production Team,<br>' \
                                     f'Kindly note that {each_item.asset_name.name} has an upcoming preventive ' \
                                     f'maintenance. The deadline for maintenance is set to be on' \
                                     f' {each_item.next_maintenance_date}.<br>' \
                                     f'Please make prepare for the maintenance to avoid any inconveniences.<br>' \
                                     f'Click the link below to submit preventive maintenance report<br>' \
                                     f'https://odoo.neiltd.com/web#id={maintenance.id}&amp;view_type=form&amp;model=maintenance.request' \
                                     f'<br>Kind regards' \
                                     f'<br>'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': 'cnc@neiltd.com, pm@neiltd.com, maintenance@neiltd.com',
                                        'subject': f'Semi Annual {each_item.asset_name.name} Preventive Maintenance',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)
                elif each_item.frequency.name == 'Quarterly':
                    existing = self.env['maintenance.request'].search([('stage_id', '=', state.id),
                                                                       ('equipment_id', '=', each.id),
                                                                       ('frequency.name', '=', 'Quarterly')])
                    if existing:
                        pass
                    else:
                        f_id = self.env['frequency.model'].search([('name', '=', 'Quarterly')])
                        maintenance = self.env['maintenance.request'].create({
                            'name': 'Machine Preventive Maintenance',
                            'frequency': f_id.id,
                            'maintenance_type': 'preventive',
                            'equipment_id': each_item.asset_name.id,
                            'stage_id': state.id,
                            'maintenance_date': fields.Datetime.now() + timedelta(days=3),
                        })
                        template = self.env.ref('maintenance_inheritance.mail_template_maintenance')
                        email_body = f'To Maintenance & Production Team,<br>' \
                                     f'Kindly note that {each_item.asset_name.name} has an upcoming preventive ' \
                                     f'maintenance. The deadline for maintenance is set to be on' \
                                     f' {each_item.next_maintenance_date}.<br>' \
                                     f'Please make prepare for the maintenance to avoid any inconveniences.<br>' \
                                     f'Click the link below to submit preventive maintenance report<br>' \
                                     f'https://odoo.neiltd.com/web#id={maintenance.id}&amp;view_type=form&amp;model=maintenance.request' \
                                     f'<br>Kind regards' \
                                     f'<br>'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': 'cnc@neiltd.com, pm@neiltd.com, maintenance@neiltd.com',
                                        'subject': f'Quarterly {each_item.asset_name.name} Preventive Maintenance',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)
                elif each_item.frequency.name == 'Monthly':
                    existing = self.env['maintenance.request'].search([('stage_id', '=', state.id),
                                                                       ('equipment_id', '=', each.id),
                                                                       ('frequency.name', '=', 'Monthly')])
                    if existing:
                        pass
                    else:
                        f_id = self.env['frequency.model'].search([('name', '=', 'Monthly')])
                        maintenance = self.env['maintenance.request'].create({
                            'name': 'Machine Preventive Maintenance',
                            'frequency': f_id.id,
                            'maintenance_type': 'preventive',
                            'equipment_id': each_item.asset_name.id,
                            'stage_id': state.id,
                            'maintenance_date': fields.Datetime.now() + timedelta(days=3),
                        })
                        template = self.env.ref('maintenance_inheritance.mail_template_maintenance')
                        email_body = f'To Maintenance & Production Team,<br>' \
                                     f'Kindly note that {each_item.asset_name.name} has an upcoming preventive ' \
                                     f'maintenance. The deadline for maintenance is set to be on' \
                                     f' {each_item.next_maintenance_date}.<br>' \
                                     f'Please make prepare for the maintenance to avoid any inconveniences.<br>' \
                                     f'Click the link below to submit preventive maintenance report<br>' \
                                     f'https://odoo.neiltd.com/web#id={maintenance.id}&amp;view_type=form&amp;model=maintenance.request' \
                                     f'<br>Kind regards' \
                                     f'<br>'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': 'cnc@neiltd.com, pm@neiltd.com, maintenance@neiltd.com',
                                        'subject': f'Monthly {each_item.asset_name.name} Preventive Maintenance',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)
                elif each_item.frequency.name == 'Semi Monthly':
                    existing = self.env['maintenance.request'].search([('stage_id', '=', state.id),
                                                                       ('equipment_id', '=', each.id),
                                                                       ('frequency.name', '=', 'Semi Monthly')])
                    if existing:
                        pass
                    else:
                        f_id = self.env['frequency.model'].search([('name', '=', 'Semi Monthly')])
                        maintenance = self.env['maintenance.request'].create({
                            'name': 'Machine Preventive Maintenance',
                            'frequency': f_id.id,
                            'maintenance_type': 'preventive',
                            'equipment_id': each_item.asset_name.id,
                            'stage_id': state.id,
                            'maintenance_date': fields.Datetime.now() + timedelta(days=3),
                        })
                        template = self.env.ref('maintenance_inheritance.mail_template_maintenance')
                        email_body = f'To Maintenance & Production Team,<br>' \
                                     f'Kindly note that {each_item.asset_name.name} has an upcoming preventive ' \
                                     f'maintenance. The deadline for maintenance is set to be on' \
                                     f' {each_item.next_maintenance_date}.<br>' \
                                     f'Please make prepare for the maintenance to avoid any inconveniences.<br>' \
                                     f'Click the link below to submit preventive maintenance report<br>' \
                                     f'https://odoo.neiltd.com/web#id={maintenance.id}&amp;view_type=form&amp;model=maintenance.request' \
                                     f'<br>Kind regards' \
                                     f'<br>'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': 'cnc@neiltd.com, pm@neiltd.com, maintenance@neiltd.com',
                                        'subject': f'Semi Monthly {each_item.asset_name.name} Preventive Maintenance',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)
                elif each_item.frequency.name == 'Weekly':
                    print('At weekly')
                    existing = self.env['maintenance.request'].search([('stage_id', '=', state.id),
                                                                       ('equipment_id', '=', each.id),
                                                                       ('frequency.name', '=', 'Weekly')])
                    if existing:
                        pass

                    else:
                        f_id = self.env['frequency.model'].search([('name', '=', 'Weekly')])
                        maintenance = self.env['maintenance.request'].create({
                            'name': 'Machine Preventive Maintenance',
                            'frequency': f_id.id,
                            'maintenance_type': 'preventive',
                            'equipment_id': each_item.asset_name.id,
                            'stage_id': state.id,
                            'maintenance_date': fields.Datetime.now() + timedelta(days=3),
                        })
                        template = self.env.ref('maintenance_inheritance.mail_template_maintenance')
                        email_body = f'To Maintenance & Production Team,<br>' \
                                     f'Kindly note that {each_item.asset_name.name} has an upcoming preventive ' \
                                     f'maintenance. The deadline for maintenance is set to be on' \
                                     f' {each_item.next_maintenance_date}.<br>' \
                                     f'Please make prepare for the maintenance to avoid any inconveniences.<br>' \
                                     f'Click the link below to submit preventive maintenance report<br>' \
                                     f'https://odoo.neiltd.com/web#id={maintenance.id}&amp;view_type=form&amp;model=maintenance.request' \
                                     f'<br>Kind regards' \
                                     f'<br>'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': 'cnc@neiltd.com, pm@neiltd.com, maintenance@neiltd.com',
                                        'subject': f'Weekly {each_item.asset_name.name} Preventive Maintenance',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)
                elif each_item.frequency.name == 'Daily':
                    print('At daily')
                    existing = self.env['maintenance.request'].search([('stage_id', '=', state.id),
                                                                       ('equipment_id', '=', each.id),
                                                                       ('frequency.name', '=', 'Daily')])
                    if existing:
                        template = self.env.ref('maintenance_inheritance.mail_template_maintenance')
                        email_body = f'To Maintenance & Production Team,<br>' \
                                     f'Kindly note that {each_item.asset_name.name} has an upcoming preventive ' \
                                     f'maintenance. The deadline for maintenance is set to be on' \
                                     f' {each_item.next_maintenance_date}.<br>' \
                                     f'Please make prepare for the maintenance to avoid any inconveniences.<br>' \
                                     f'Click the link below to submit preventive maintenance report<br>' \
                                     f'https://odoo.neiltd.com/web#id={existing.id}&amp;view_type=form&amp;model=maintenance.request' \
                                     f'<br>Kind regards' \
                                     f'<br>'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': 'cnc@neiltd.com, pm@neiltd.com, maintenance@neiltd.com',
                                        'subject': f'Daily {each_item.asset_name.name} Preventive Maintenance',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)
                    else:
                        print('Creating Daily')
                        f_id = self.env['frequency.model'].search([('name', '=', 'Daily')])
                        maintenance = self.env['maintenance.request'].create({
                            'name': 'Machine Preventive Maintenance',
                            'frequency': f_id.id,
                            'maintenance_type': 'preventive',
                            'equipment_id': each_item.asset_name.id,
                            'stage_id': state.id,
                            'maintenance_date': fields.Datetime.now() + timedelta(days=1),
                        })
                        template = self.env.ref('maintenance_inheritance.mail_template_maintenance')
                        email_body = f'To Maintenance & Production Team,<br>' \
                                     f'Kindly note that {each_item.asset_name.name} has an upcoming preventive ' \
                                     f'maintenance. The deadline for maintenance is set to be on' \
                                     f' {each_item.next_maintenance_date}.<br>' \
                                     f'Please make prepare for the maintenance to avoid any inconveniences.<br>' \
                                     f'Click the link below to submit preventive maintenance report<br>' \
                                     f'https://odoo.neiltd.com/web#id={maintenance.id}&amp;view_type=form&amp;model=maintenance.request' \
                                     f'<br>Kind regards' \
                                     f'<br>'
                        template.write({'email_from': 'info@neiltd.com',
                                        'email_to': 'cnc@neiltd.com, pm@neiltd.com, maintenance@neiltd.com',
                                        'subject': f'Daily {each_item.asset_name.name} Preventive Maintenance',
                                        'body_html': email_body})
                        template.send_mail(self.id, force_send=True)
                        # return True
                else:
                    print('Wait for next time sir')


class FrequencyLogCron(models.TransientModel):
    _name = "cron.log"
    _description = 'Frequency Log Model'

    preventive_id = fields.Many2one('maintenance.equipment', string='Relation ID', required=True)
    frequency = fields.Many2many('frequency.model', string='Maintenance Frequency', readonly=True)
    asset = fields.Char(string='Asset', readonly=True)
