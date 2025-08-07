from odoo import models, fields, api


class YourModel(models.Model):
    _name = 'port.check'
    _description = 'Port Check Model'

    serial_number = fields.Char(string="Serial Number")
    # Ports
    usb = fields.Integer('USB-A Ports')
    usb_c = fields.Integer('USB-C Ports')
    ethernet_port = fields.Integer('Ethernet Ports')
    vga = fields.Integer('VGA Ports')
    display = fields.Integer('Display Ports')
    hdmi = fields.Integer('HDMI Port')
    dvi = fields.Integer('DVI Ports')
    power = fields.Integer('Power Supply')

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
    # HDMI
    hdmi1 = fields.Boolean('HDMI Port-1')
    hdmi2 = fields.Boolean('HDMI Port-2')
    net_card = fields.Boolean(string='Bluetooth & WIFI', default=False)
    bluetooth = fields.Boolean(string='Touch Screen', default=False)
    fingerprint = fields.Boolean(string='Fingerprint', default=False)
    headphone = fields.Boolean(string='Headphone Jack', default=False)
    trackpad = fields.Boolean(string='TrackPad', default=False)
    track_point = fields.Boolean(string='TrackPoint', default=False)
    camera = fields.Boolean(string='Camera', default=False)
    speakers = fields.Boolean(string='Speaker', default=False)
    face = fields.Boolean(string='Face Recognition', default=False)
    cd = fields.Boolean(string='CD Drive', default=False)
    sc_card = fields.Boolean(string='SC Card', default=False)
    fan = fields.Boolean(string='Fan', default=False)
    monitor = fields.Boolean(string='Asset Display', default=False)
    keyboard = fields.Boolean(string='Keyboard', default=False)
    ethernet = fields.Boolean(string='Ethernet', default=False)

    net_available = fields.Char(string='Available', readonly=True)
    bluetooth_available = fields.Char(string='Available', readonly=True)
    fingerprint_available = fields.Char(string='Available', readonly=True)
    headphone_available = fields.Char(string='Available', readonly=True)
    trackpad_available = fields.Char(string='Available', readonly=True)
    track_point_available = fields.Char(string='Available', readonly=True)
    camera_available = fields.Char(string='Available', readonly=True)
    speakers_available = fields.Char(string='Available', readonly=True)
    face_available = fields.Char(string='Available', readonly=True)
    cd_available = fields.Char(string='Available', readonly=True)
    sc_card_available = fields.Char(string='Available', readonly=True)
    fan_available = fields.Char(string='Available', readonly=True)

    # Check Methods
    def save_check(self):
        box = self.env['asset.item'].search([('serial_number', '=', self.serial_number)])
        box.asset_checked = 'yes'
        box.submit_registration()
        self.hdmi_check_function()
        self.usb_c_check_fn()
        self.ethernet_check_fn()
        self.power_check_fn()
        self.vga_check_fn()
        self.display_check_fn()
        self.dvi_check_fn()
        self.usb_a_check_fn()
        if self.net_card and box.net_card:
            box.net_card_check = True
        if self.bluetooth and box.bluetooth:
            box.bluetooth_check = True
        if self.fingerprint and box.fingerprint:
            box.fingerprint_check = True
        if self.headphone and box.headphone:
            box.headphone_check = True
        if self.trackpad and box.trackpad:
            box.trackpad_check = True
        if self.track_point and box.track_point:
            box.track_point_check = True
        if self.camera and box.camera:
            box.camera_check = True
        if self.speakers and box.speakers:
            box.speakers_check = True
        if self.face and box.face:
            box.face_check = True
        if self.cd and box.fan:
            box.cd_check = True
        if self.sc_card and box.sc_card:
            box.sc_card_check = True
        if self.fan and box.fan:
            box.fan_check = True
        if self.monitor:
            box.monitor = True
        if self.keyboard:
            box.keyboard = True

    # usb-a
    @api.depends('usb1', 'usb2', 'usb3', 'usb4', 'usb5', 'usb6', 'usb7', 'usb8', 'usb9', 'usb10')
    def usb_a_check_fn(self):
        for record in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(record.usb, 10)

            # Check if the first N ports are all True
            ports_working = all(getattr(record, f'usb{i}') for i in range(1, num_ports_to_check + 1))
            box = self.env['asset.item'].search([('serial_number', '=', self.serial_number)])

            # Update a computed field or perform any other action based on the result
            if ports_working:
                if self.usb > 0:

                    box.usb_a_check = 'working'
            else:
                print('John do some check')
                box.usb_a_check = 'faulty'

    # usbc
    @api.depends('usb_c1', 'usb_c2', 'usb_c3', 'usb_c4', 'usb_c5')
    def usb_c_check_fn(self):
        for port_c in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(port_c.usb_c, 5)

            # Check if the first N ports are all True
            ports_working = all(getattr(port_c, f'usb{i}') for i in range(1, num_ports_to_check + 1))
            box = self.env['asset.item'].search([('serial_number', '=', self.serial_number)])

            # Update a computed field or perform any other action based on the result
            if ports_working:
                if self.usb_c > 0:
                    box.usb_c_check = 'working'
            else:
                print('John do some check')
                box.usb_c_check = 'faulty'

    # Ethernet
    @api.depends('ethernet_1', 'ethernet_2', 'ethernet_3', 'ethernet_4', 'ethernet_5')
    def ethernet_check_fn(self):
        for ethernet in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(ethernet.ethernet_port, 5)

            # Check if the first N ports are all True
            ports_working = all(getattr(ethernet, f'usb{i}') for i in range(1, num_ports_to_check + 1))
            box = self.env['asset.item'].search([('serial_number', '=', self.serial_number)])
            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All Ethernet Ports Are Ok')
                if self.ethernet_port > 0:
                    box.ethernet_port_check = 'working'
            else:
                print('John do some check')
                box.ethernet_port_check = 'faulty'

    # Power
    @api.depends('Power1', 'Power2')
    def power_check_fn(self):
        for power_port in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(power_port.power, 2)

            # Check if the first N ports are all True
            ports_working = all(getattr(power_port, f'usb{i}') for i in range(1, num_ports_to_check + 1))
            box = self.env['asset.item'].search([('serial_number', '=', self.serial_number)])

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All Power Ports Are Ok')
                if self.power > 0:
                    box.power_check = 'working'
            else:
                print('John do some check')
                box.power_check = 'faulty'

    # DVI
    @api.depends('dvi1', 'dvi2')
    def dvi_check_fn(self):
        for dvi_ports in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(dvi_ports.dvi, 2)

            # Check if the first N ports are all True
            ports_working = all(getattr(dvi_ports, f'dvi{i}') for i in range(1, num_ports_to_check + 1))
            box = self.env['asset.item'].search([('serial_number', '=', self.serial_number)])

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All DVI Ports Are Ok')
                if self.dvi > 0:
                    box.dvi_check = 'working'
            else:
                print('John do some check')
                box.dvi_check = 'faulty'

    # VGA
    @api.depends('vga1', 'vga2')
    def vga_check_fn(self):
        for vag_ports in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(vag_ports.vga, 2)

            # Check if the first N ports are all True
            ports_working = all(getattr(vag_ports, f'vga{i}') for i in range(1, num_ports_to_check + 1))
            box = self.env['asset.item'].search([('serial_number', '=', self.serial_number)])

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All VGA Ports Are Ok')
                if self.vga > 0:
                    box.vga_check = 'working'
            else:
                print('John do some check')
                box.vga_check = 'faulty'

    @api.depends('hdmi1', 'hdmi2')
    def hdmi_check_function(self):
        for hdmi_ports in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(hdmi_ports.hdmi, 2)

            # Check if the first N ports are all True
            ports_working = all(getattr(hdmi_ports, f'vga{i}') for i in range(1, num_ports_to_check + 1))
            box = self.env['asset.item'].search([('serial_number', '=', self.serial_number)])

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All VGA Ports Are Ok')
                if self.hdmi > 0:
                    box.hdmi_check = 'working'
            else:
                print('John do some check')
                box.hdmi_check = 'faulty'
    # Display

    @api.depends('display1', 'display2')
    def display_check_fn(self):
        for display_ports in self:
            # Get the number of ports to check based on the 'usb' field
            num_ports_to_check = min(display_ports.display, 2)

            # Check if the first N ports are all True
            ports_working = all(getattr(display_ports, f'display{i}') for i in range(1, num_ports_to_check + 1))
            box = self.env['asset.item'].search([('serial_number', '=', self.serial_number)])

            # Update a computed field or perform any other action based on the result
            if ports_working:
                print('All Power Display Are Ok')
                if self.display > 0:
                    box.display_check = 'working'
            else:
                print('John do some check')
                box.display_check = 'faulty'
