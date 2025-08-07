from odoo import api, fields, models, tools
from odoo.exceptions import ValidationError


class AssetItm(models.Model):
    _name = "preventive.maintenance"
    _description = 'Asset Preventive Maintenance'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    # _rec_name = 'asset_number'

    connector_number = fields.Char(string='Asset Number',
                                   default=lambda self: self.env['ir.sequence'].next_by_code('asset.item.sequence'))
    name = fields.Char(string='Asset Name', tracking=True, readonly=True)
    state = fields.Selection(
        selection=[
            ("one", "start"),
            ("tow", "Image B4"),
            ("three", "Component"),
            ("four", "Peripheral"),
            ("five", "Full report"),
            ("six", "submitted"),
            ("seven", "Approved"),
            ("eight", "Rejected"),
        ],
        default="one",
        tracking=True,
        index=True, readonly=True

    )
    done_state = fields.Selection([('timely', 'On Time'), ('delayed', 'Delayed')])
    asset_type = fields.Selection([('unit', 'Unit')], default='unit', string="Asset Type", readonly=True)
    asset_category = fields.Char('Asset Category', readonly=True)
    model = fields.Char(string="Model", readonly=True)
    manufacturer = fields.Char(string="Manufacturer", readonly=True)
    serial_number = fields.Char(string="Serial Number", readonly=True)
    maintenance_date = fields.Datetime('Next Date Of Maintenance', readonly=True)
    image = fields.Binary(string='Image', attachment=True, store=True)

    # Ports
    usb = fields.Integer('USB-A Ports', readonly=True)
    usb_c = fields.Integer('USB-C Ports', readonly=True)
    ethernet_port = fields.Integer('Ethernet Ports', readonly=True)
    vga = fields.Integer('VGA Ports', readonly=True)
    display = fields.Integer('Display Ports', readonly=True)
    hdmi = fields.Integer('HDMI Port', readonly=True)
    dvi = fields.Integer('DVI Ports', readonly=True)
    power = fields.Integer('Power Supply', readonly=True)

    # Checks Ports
    usb_a_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')],
                                   string='USB-A port', readonly=True)
    usb_c_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')],
                                   default='working', string='USB-C', readonly=True)
    ethernet_port_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')],
                                           string='Ethernet', readonly=True)
    vga_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='VGA', readonly=True)
    display_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='Display', readonly=True)
    hdmi_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='HDMI', readonly=True)
    dvi_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='DVI', readonly=True)
    power_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='Power', readonly=True)
    asset_final = fields.Selection([('good', 'Good condition'), ('non_critical', 'Non Critical'),
                                    ('critical', 'Critical'), ('damaged', 'Damaged')], string='Asset Final Condition')
    hod_comments = fields.Text('Approval Remarks')
    asset_condition = fields.Selection([('working', 'Good Condition'), ('faulty', 'Faulty')],
                                       string='Asset Condition')
    component_Condition = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')],
                                           default='working', string='Component Condition', readonly=True)
    peripheral_state = fields.Selection([('working', 'Working'), ('faulty', 'Faulty'), ('check', 'Action Taken')],
                                        default='working', string='Peripheral Condition', readonly=True)
    cleaned = fields.Selection([('clean', 'Cleaned')], string='Asset Cleaned ?')
    image_before = fields.Binary(string='Image Before', attachment=True, store=True)
    image_after = fields.Binary(string='Image After', attachment=True, store=True)
    comments = fields.Text('Remarks')
    reason_for_delay = fields.Text('Reason For Delay')
    peripherals_related = fields.Many2many('peripherals', string='Assigned Peripherals')
    monitor = fields.Boolean(string='Monitor', default=False)
    keyboard = fields.Boolean(string='Keyboard', default=False)
    monitor_state = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')],
                                     default='working', string='Monitor Condition', readonly=True)
    keyboard_state = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')],
                                      default='working', string='Keyboard Condition', readonly=True)

    # Port check generate
    # USB A
    usb1 = fields.Boolean('USB-A Port-1')
    usb2 = fields.Boolean('USB-A Port-2')
    usb3 = fields.Boolean('USB-A Port-3')
    usb4 = fields.Boolean('USB-A Port-4')
    usb5 = fields.Boolean('USB-A Port-5')
    usb6 = fields.Boolean('USB-A Port-6')
    usb7 = fields.Boolean('USB-A Port-7')
    usb8 = fields.Boolean('USB-A Port-8')
    usb9 = fields.Boolean('USB-A Port-9')
    usb10 = fields.Boolean('USB-A Port-10')

    # USB C
    usb_c1 = fields.Boolean('USB-c Port-1')
    usb_c2 = fields.Boolean('USB-c Port-2')
    usb_c3 = fields.Boolean('USB-c Port-3')
    usb_c4 = fields.Boolean('USB-c Port-4')
    usb_c5 = fields.Boolean('USB-c Port-5')
    # Ethernet
    ethernet_1 = fields.Boolean('Ethernet Port-1')
    ethernet_2 = fields.Boolean('Ethernet Port-2')
    ethernet_3 = fields.Boolean('Ethernet Port-3')
    ethernet_4 = fields.Boolean('Ethernet Port-4')
    ethernet_5 = fields.Boolean('Ethernet Port-5')
    # power_cables
    Power1 = fields.Boolean('Power Port')
    Power2 = fields.Boolean('Power Port-2')
    # Display
    display1 = fields.Boolean('Display Port-1')
    display2 = fields.Boolean('Display Port-2')
    # VGA
    vga1 = fields.Boolean('VGA Port-1')
    vga2 = fields.Boolean('VGA Port-2')
    # DVI
    dvi1 = fields.Boolean('DVI Port-1')
    dvi2 = fields.Boolean('DVI Port-2')

    # Preventive Maintenance Report step one
    def preventive_maintenance_report(self):
        print('Step one')
        self.state = 'tow'
        self.ensure_one()
        return {
            'name': 'Preventive Maintenance',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'preventive.maintenance',
            'res_id': self.id,
            'view_id': self.env.ref('asset-management.preventive_maintenance_step_one').id,
            'target': 'new'
        }

    # Step Two

    def next(self):
        self.usb_c_check_fn()
        self.ethernet_check_fn()
        self.power_check_fn()
        self.vga_check_fn()
        self.display_check_fn()
        self.dvi_check_fn()
        self.usb_a_check_fn()
        if self.monitor:
            self.monitor_state = 'working'
        else:
            self.monitor_state = 'faulty'
        if self.keyboard:
            self.keyboard_state = 'working'
        else:
            self.keyboard_state = 'faulty'
        print('Step Tow')
        self.state = 'three'
        self.compute_done_state()
        related_peripheral = self.env['peripherals'].search([('parent_asset', '=', self.serial_number)])
        if related_peripheral:
            related_peripheral.peripheral_condition = 'new'
            related_peripheral.preventive = 'on'

        related_components = self.env['component'].search([('parent_asset', '=', self.serial_number)])
        if related_components:
            related_components.component_condition = 'new'
            print('Check component')
            return {
                'name': 'Preventive Maintenance',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban',
                'res_model': 'component',
                'domain': [('parent_asset', '=', self.serial_number)],
                'view_id': self.env.ref('asset-management.view_asset_component_kanban').id,
            }

    def step_five(self):
        box = self.env['preventive.maintenance'].search([('cleaned', '=', 'clean')])
        print(box.serial_number)
        print(box.parent_asset)
        if box:
            return {
                'name': 'Preventive Maintenance',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'preventive.maintenance',
                'res_id': box.id,
                'view_id': self.env.ref('asset-management.preventive_maintenance_step_five').id,
            }

    def view_report(self):
        self.ensure_one()
        return {
            'name': 'Preventive Maintenance Report',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'preventive.maintenance',
            'view_id': self.env.ref('asset-management.preventive_maintenance_final_report').id,
        }

    # usb-a
    @api.depends('usb1', 'usb2', 'usb3', 'usb4', 'usb5', 'usb6', 'usb7', 'usb8', 'usb9', 'usb10')
    def usb_a_check_fn(self):
        for record in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(record.usb, 10)

            # Check if the first N ports are all True
            ports_working = all(getattr(record, f'usb{i}') for i in range(1, num_ports_to_check + 1))

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All USB Ports Are Ok')
                self.usb_a_check = 'working'
            else:
                print('John do some check')
                self.usb_a_check = 'faulty'

        # usbc

    @api.depends('usb_c1', 'usb_c2', 'usb_c3', 'usb_c4', 'usb_c5')
    def usb_c_check_fn(self):
        for port_c in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(port_c.usb_c, 5)

            # Check if the first N ports are all True
            ports_working = all(getattr(port_c, f'usb{i}') for i in range(1, num_ports_to_check + 1))

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All USB-c Ports Are Ok')
                self.usb_c_check = 'working'
            else:
                print('John do some check')
                self.usb_c_check = 'faulty'

        # Ethernet

    @api.depends('ethernet_1', 'ethernet_2', 'ethernet_3', 'ethernet_4', 'ethernet_5')
    def ethernet_check_fn(self):
        for ethernet in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(ethernet.ethernet_port, 5)

            # Check if the first N ports are all True
            ports_working = all(getattr(ethernet, f'usb{i}') for i in range(1, num_ports_to_check + 1))

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All Ethernet Ports Are Ok')
                self.ethernet_port_check = 'working'
            else:
                print('John do some check')
                self.ethernet_port_check = 'faulty'

        # Power

    @api.depends('Power1', 'Power2')
    def power_check_fn(self):
        for power_port in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(power_port.power, 2)

            # Check if the first N ports are all True
            ports_working = all(getattr(power_port, f'usb{i}') for i in range(1, num_ports_to_check + 1))

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All Power Ports Are Ok')
                self.power_check = 'working'
            else:
                print('John do some check')
                self.power_check = 'faulty'

        # DVI

    @api.depends('dvi1', 'dvi2')
    def dvi_check_fn(self):
        for dvi_ports in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(dvi_ports.dvi, 2)

            # Check if the first N ports are all True
            ports_working = all(getattr(dvi_ports, f'dvi{i}') for i in range(1, num_ports_to_check + 1))

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All DVI Ports Are Ok')
                self.dvi_check = 'working'
            else:
                print('John do some check')
                self.dvi_check = 'faulty'

        # VGA

    @api.depends('vga1', 'vga2')
    def vga_check_fn(self):
        for vag_ports in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(vag_ports.vga, 2)

            # Check if the first N ports are all True
            ports_working = all(getattr(vag_ports, f'vga{i}') for i in range(1, num_ports_to_check + 1))

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All VGA Ports Are Ok')
                self.vga_check = 'working'
            else:
                print('John do some check')
                self.vga_check = 'faulty'

        # Display

    @api.depends('display1', 'display2')
    def display_check_fn(self):
        for display_ports in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(display_ports.display, 2)

            # Check if the first N ports are all True
            ports_working = all(getattr(display_ports, f'display{i}') for i in range(1, num_ports_to_check + 1))

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All Power Display Are Ok')
                self.display_check = 'working'
            else:
                print('John do some check')
                self.display_check = 'faulty'

    def submit_report(self):
        self.state = 'six'
        gun = self.env['peripherals'].search([('parent_asset', '=', self.serial_number), ('preventive', '=', 'on')])
        gun.preventive = 'done'
        to_approve = self.env['asset.item'].search([('serial_number', '=', self.serial_number)])
        to_approve.maintenance_status = 'approval'
        if self.asset_condition == 'working':
            template = self.env.ref('asset-management.mail_template')
            dep = self.env['hr.department'].search([('name', '=', 'IT & ERP')])
            email_body = f'Dear {dep.manager_id.name} ,<br>' \
                         f'Kindly note that Asset preventive maintenance for {self.name}' \
                         f' has been sent to you ' \
                         f'for approval.<br> ' \
                         f'Click the link below to view the report and Approve/ Reject' \
                         f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;' \
                         f'view_type=form&amp;model=preventive.maintenance' \
                         f'<br>Kind regards'
            template.write(
                {'email_to': dep.manager_id.work_email, 'subject': f'Preventive Maintenance Approval Request',
                 'body_html': email_body})

            # Send the email
            template.send_mail(self.id, force_send=True)

            # Create a message in the chatter
            self.message_post(body=email_body, subject=f'Preventive Maintenance Approval Request')
            return {
                'name': 'IT Asset List',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'asset.item',
            }
        else:
            template = self.env.ref('asset-management.mail_template')
            dep = self.env['hr.department'].search([('name', '=', 'IT & ERP')])
            email_body = f'Dear {dep.manager_id.name} ,<br>' \
                         f'Kindly note that Asset preventive maintenance for {self.name}' \
                         f' has been sent to you ' \
                         f'for approval.<br> ' \
                         f'IT assistant has identified the asset to be faulty, this might need more attention.' \
                         f'Click the link below to view the report and Approve/ Reject' \
                         f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;' \
                         f'view_type=form&amp;model=preventive.maintenance' \
                         f'<br>Kind regards'
            template.write(
                {'email_to': dep.manager_id.work_email, 'subject': f'Preventive Maintenance Approval Request',
                 'body_html': email_body})

            # Send the email
            template.send_mail(self.id, force_send=True)

            # Create a message in the chatter
            self.message_post(body=email_body, subject=f'Preventive Maintenance Approval Request')

            return {
                'name': 'IT Asset List',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban,tree,form',
                'res_model': 'asset.item',
            }

    def approve_report(self):
        if self.peripheral_state == 'faulty':
            raise ValidationError('Kindly Do Peripheral Check First')
        else:
            test_view = self.env.ref('asset-management.approval_wizad')
            return {
                'type': 'ir.actions.act_window',
                'name': 'Approval Remarks',
                'res_model': 'hod.approval',
                'view_mode': 'form',
                'target': 'new',
                'view_id': test_view.id,
                'context': {
                    'preventive_id': self.id,  # Pass the current record's ID to the wizard
                },
            }

    @api.depends('maintenance_date')
    def compute_done_state(self):
        for record in self:
            if record.maintenance_date:
                current_datetime = fields.Datetime.now()
                maintenance_datetime = fields.Datetime.from_string(record.maintenance_date)

                if maintenance_datetime < current_datetime:
                    record.done_state = 'delayed'
                else:
                    record.done_state = 'timely'

    def peripheral_approval_check(self):
        jim = self.env['peripherals'].search([('parent_asset', '=', self.serial_number),
                                              ('peripheral_condition', '=', 'faulty')])
        jim.need_check = 'yes'
        print('Called & Responding')
        return {
            'name': 'Preventive Maintenance',
            'type': 'ir.actions.act_window',
            'view_mode': 'kanban',
            'res_model': 'peripherals',
            'domain': [('parent_asset', '=', self.serial_number), ('peripheral_condition', '=', 'faulty')],
            'view_id': self.env.ref('asset-management.view_peripheral_assets_kanban').id,
        }

    def continue_maintenance(self):
        print('Going on')
        if self.state == 'tow':
            self.ensure_one()
            return {
                'name': 'Preventive Maintenance',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'preventive.maintenance',
                'res_id': self.id,
                'view_id': self.env.ref('asset-management.preventive_maintenance_step_one').id,
                'target': 'new'
            }
        elif self.state == 'three' or self.state == 'four':
            self.compute_done_state()
            related_peripheral = self.env['peripherals'].search([('parent_asset', '=', self.serial_number)])
            if related_peripheral:
                related_peripheral.peripheral_condition = 'new'
                related_peripheral.preventive = 'on'

            related_components = self.env['component'].search([('parent_asset', '=', self.serial_number)])
            if related_components:
                related_components.component_condition = 'new'
                print('Check component')
                return {
                    'name': 'Preventive Maintenance',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'kanban',
                    'res_model': 'component',
                    'domain': [('parent_asset', '=', self.serial_number)],
                    'view_id': self.env.ref('asset-management.view_asset_component_kanban').id,
                }
        elif self.sate == 'five':
            return {
                'name': 'Preventive Maintenance',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'preventive.maintenance',
                'domain': [('serial_number', '=', self.serial_number), ('state', '=', 'five')],
                'view_id': self.env.ref('asset-management.preventive_maintenance_form').id,
            }
