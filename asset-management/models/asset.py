from odoo import api, fields, models, tools
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta

from odoo.exceptions import ValidationError


# ---------------------------------------------------------------
# Components Model
# ----------------------------------------------------------------

class AssetComponents(models.Model):
    _name = "component"
    _description = 'Component Assets'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    asset_category_component = fields.Many2one('selection.items', string='Asset Type',
                                               domain="[('field_type', '=', 'Component_it')]")

    manufacturer = fields.Char(string="Manufacturer")
    model = fields.Char('Model')
    serial_number = fields.Char(string="Serial Number")
    size = fields.Char(string="Size")
    purchase_date = fields.Date('Purchase Date')
    requisition_no = fields.Many2one('purchase.order', string='LPO Number')
    price = fields.Char("Price (+ VAT)")
    parent_asset_component = fields.Many2one('asset.item', string='Peripherals')
    parent_asset = fields.Char('Parent Asset')
    filter = fields.Char('filter')
    component_condition = fields.Selection([('new', '---'), ('working', 'Good Condition'),
                                            ('faulty', 'Faulty')]
                                           , default='new', string='Component Condition')
    status = fields.Selection([('open', 'Open'), ('closed', 'Closed')], default='open')

    def name_get(self):
        result = []
        for record in self:
            name = record.asset_category_component.name
            result.append((record.id, name))
        return result

    def trial(self):
        print('Test')
        item = self.env['asset.item'].search([('asset_number', '=', self.parent_asset)])
        if item:
            print(item.asset_number)
            self.env['component'].create({
                'asset_category_component': item.name,
                'manufacturer': item.manufacturer,
                'model': item.model,
                'serial_number': item.serial_number,
                'size': self.size,
            })
            print('self.asset_category_component')
        else:
            print('Sorry something went wrong')

    def damaged(self):
        print([self.parent_asset])
        self.component_condition = 'faulty'
        box = self.env['preventive.maintenance']
        up = box.search([('serial_number', '=', self.parent_asset), ('state', '=', 'three')])
        up.component_Condition = 'faulty'
        up.state = 'four'
        funy = self.env['asset.item']
        asset_p = funy.search([('serial_number', '=', self.parent_asset)])
        related_components = self.env['component'].search([('parent_asset', '=', asset_p.serial_number)])
        if any(comp.component_condition == 'new' for comp in related_components):
            print('sad story')
        else:
            return {
                'name': 'Preventive Maintenance',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban',
                'res_model': 'peripherals',
                'domain': [('parent_asset', '=', self.parent_asset)],
                'view_id': self.env.ref('asset-management.view_peripheral_assets_kanban').id,
            }

    def check(self):
        self.component_condition = 'working'
        box = self.env['preventive.maintenance']
        up = box.search([('serial_number', '=', self.parent_asset), ('state', '=', 'three')])
        up.state = 'four'
        func = self.env['asset.item']
        asset_p = func.search([('serial_number', '=', self.parent_asset)])
        print([asset_p.serial_number])
        related_components = self.env['component'].search([('parent_asset', '=', asset_p.serial_number)])
        if any(comp.component_condition == 'new' for comp in related_components):
            print('sad story')
        else:
            print('hey john dont be sad')
            return {
                'name': 'Preventive Maintenance',
                'type': 'ir.actions.act_window',
                'view_mode': 'kanban',
                'res_model': 'peripherals',
                'domain': [('parent_asset', '=', self.parent_asset)],
                'view_id': self.env.ref('asset-management.view_peripheral_assets_kanban').id,
            }


# ---------------------------------------------------
# Main Asset Model
# ----------------------------------------------------
class AssetItm(models.Model):
    _name = "asset.item"
    _description = 'Main Asset Model'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'asset_number'

    asset_number = fields.Char(string='Asset Number', readonly=True)
    # Assigning an asset number

    @api.model
    def create(self, vals):
        if vals.get('asset_number') is None:
            vals['asset_number'] = self.env['ir.sequence'].next_by_code('asset.item.sequence')
        return super(AssetItm, self).create(vals)

    name = fields.Char(string='Asset Name', related='product_issued.name')
    state = fields.Selection(
        selection=[
            ("new", "NEW"),
            ("p_reg", "Pending Registration Approval"),
            ("inventory", "In IT Inventory"),
            ("issued", "Active"),
            ("repair", "Pending Repair"),
            ("bad", "Faulty"),
        ],
        default="new",
        tracking=True,
        index=True, )
    available_update = fields.Selection([('open', 'Available'), ('closed', 'No Updates')])
    asset_checked = fields.Selection([('no', 'No'), ('yes', 'Yes'), ('e', 'E')], string='Asset Checked?', default='no')
    maintenance_frequency = fields.Selection([('semi_monthly', 'Semi Monthly'), ('semi_annualy', 'Semi Annualy'),
                                              ('weekly', 'Weekly')], required=True,
                                             string='Maintenance Frequency', default='semi_annualy')

    warranty_status = fields.Boolean('Warranty Status', default=True, readonly=True)
    maintenance_status = fields.Selection([('working', 'Working'), ('coming', 'Up Coming'),
                                           ('approval', 'Pending Maintenance Approval')])
    asset_category = fields.Char(string='Asset Category', related='product_issued.categ_id.name')
    product_issued = fields.Many2one('product.product', string='Asset Model', required=True,
                                     domain="[('categ_id.parent_id.name', '=', 'IT Assets'),"
                                            " ('default_code', '=', False)]")

    Asset = fields.Many2one('product.product', string='Asset In Stock', compute='compute_asset')

    model = fields.Char(string="Model")
    software_ids = fields.Many2many('software', string='Software Installed')
    linked_ids = fields.Many2many('linked.asset', string='Linked Assets')
    # manufacturer = fields.Char(string="Manufacturer")
    manufacturer = fields.Selection([('hp', 'HP'), ('dell', 'Dell'), ('toshiba', 'Toshiba'),
                                     ('lenovo', 'Lenovo'), ('apple', 'Apple'),
                                     ('acer', 'Acer'), ('asus', 'Asus')], string="Manufacturer")
    vendor_id = fields.Many2one('res.partner', string="Vendors")
    serial_number = fields.Char(string="Serial Number")
    peripherals_ids = fields.Many2many('peripherals', 'parent_asset_item', string='Assigned Peripherals')
    component_ids = fields.Many2many('component', 'parent_asset_component', string='Assigned Components')

    bios_serial_number = fields.Char('Bios Serial Number')
    size = fields.Char(string="Size")
    purchase_date = fields.Date('Purchase Date')
    requisition_no = fields.Char(string="Requisition No")
    price = fields.Float("Price (+ VAT)")
    lpo = fields.Many2one('purchase.order', string='LPO Number')
    warranty = fields.Integer('Warranty (in months)')
    warranty_expiry = fields.Date('Warranty Expiry Date', readonly=True)
    maintenance_date = fields.Date('Next Date Of Maintenance', redonly=False)
    issued_to = fields.Many2one('hr.employee', string='Issued To')
    issue_reason = fields.Text('Issue Reason')
    issue_remarks = fields.Text('Issue Remarks')
    asset_type = fields.Selection([('unit', 'Unit')], default='unit', string="Asset Type")

    # laptop/Desktop additions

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
    ethernet = fields.Boolean(string='Ethernet Port', default=False)
    image = fields.Binary(string='Image', attachment=True, store=True)
    # Checks Ports
    usb_a_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='USB-A port Status')
    usb_c_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='USB-C port status')
    ethernet_port_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')],
                                           string='Ethernet port status')
    vga_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='VGA port status')
    display_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='Display port status')
    hdmi_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='HDMI port status')
    dvi_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='DVI port status')
    power_check = fields.Selection([('working', 'Working'), ('faulty', 'Faulty')], string='Power port status')

    # Processor details
    graph_manufacturer = fields.Many2one('selection.items', string='Manufacturer',
                                         domain="[('field_type', '=', 'manufacturer')]")
    processor_det = fields.Char('Processor Details')
    # Graphics
    manu_graph = fields.Many2one('selection.items', string='Manufacturer',
                                 domain="[('field_type', '=', 'manufacturer')]")
    size_det = fields.Char('Size Details')
    # Ram Details
    form_factor = fields.Many2one('selection.items', string='Form Factor',
                                  domain="[('field_type', '=', 'f_factor')]")
    ram_det = fields.Char('RAM Details')
    slot = fields.Integer('Slot Details', default=2)

    # Ports
    usb = fields.Integer('USB-A Ports')
    usb_c = fields.Integer('USB-C Ports')
    ethernet_port = fields.Integer('Ethernet Ports')
    vga = fields.Integer('VGA Ports')
    display = fields.Integer('Display Ports')
    hdmi = fields.Integer('HDMI Port')
    dvi = fields.Integer('DVI Ports')
    power = fields.Integer('Power Supply')
    uom_id = fields.Many2one('uom.uom', string="Unit Of Measure", related='product_issued.uom_id')

    # transfer fields
    source_location_id = fields.Many2one('stock.location', 'source',
                                         default=lambda self: self.warehouse_stock())
    purchase_source = fields.Many2one('stock.location', 'source',
                                      default=lambda self: self.get_source_location())
    # destination_location_id = 70
    destination = fields.Many2one('stock.location', 'source',
                                  default=lambda self: self.source_type())
    picking_type_id = fields.Many2one('stock.picking.type', 'Purchase Operation Type',
                                      default=lambda self: self._default_picking_type())
    transfer_initiated = fields.Boolean(default=False)
    transfer_id = fields.Many2one('stock.picking', string='Transfer')
    update_trigger = fields.Char(string='Update Trigger', compute='update_relationship', store=True)

    def trial(self):
        self.env['software'].get_number_of_asset_with_the_software()

    # asset update on reject maintenance approval
    def call_from_transient(self):
        self.maintenance_status = 'coming'
        self.write({'maintenance_date': (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')})

    # on approval
    def asset_maintenance_good(self):
        self.maintenance_status = 'working'
        if self.maintenance_frequency == 'semi_annualy':
            self.write({'maintenance_date': (datetime.now() + timedelta(days=6 * 30)).strftime('%Y-%m-%d')})
        elif self.maintenance_frequency == 'weekly':
            self.write({'maintenance_date': (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')})
        else:
            self.write({'maintenance_date': (datetime.now() + timedelta(days=15)).strftime('%Y-%m-%d')})

    def asset_maintenance_critical(self):
        self.maintenance_status = 'coming'
        self.state = 'repair'
        self.write({'maintenance_date': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')})
        print('Connect to the Helpdesk')
        template = self.env.ref('asset-management.mail_template')
        email_body = f'To IT Team ,<br>' \
                     f'Kindly note that IT Asset {self.name}' \
                     f' issued to {self.issued_to.name}, needs some repair. <br>' \
                     f'Click the link below to view the report' \
                     f'<br>https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;' \
                     f'view_type=form&amp;model=preventive.maintenance' \
                     f'<br>Kind regards'
        template.write({'email_to': 'info@neiltd.cocm', 'subject': f'Preventive Maintenance Approved',
                        'body_html': email_body})

    @api.depends('name')
    def compute_asset(self):
        for record in self:
            product = self.env['product.product'].search([('name', '=', record.name)], limit=1)
            record.Asset = product

    @api.depends('peripherals_ids.status', 'component_ids.status', 'linked_ids.status')
    def update_relationship(self):
        if any(per.status == 'open' for per in self.peripherals_ids):
            self.available_update = 'open'
        elif any(per.status == 'open' for per in self.component_ids):
            self.available_update = 'open'
        elif any(per.status == 'open' for per in self.linked_ids):
            self.available_update = 'open'
        else:
            self.available_update = 'closed'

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
    #HDMI
    hdmi1 = fields.Boolean('HDMI Port-1')
    hdmi2 = fields.Boolean('HDMI Port-2')

    # Features Condition that were checked
    net_card_check = fields.Boolean(string='Bluetooth & WIFI', default=False)
    bluetooth_check = fields.Boolean(string='Touch Screen', default=False)
    fingerprint_check = fields.Boolean(string='Fingerprint', default=False)
    headphone_check = fields.Boolean(string='Headphone Jack', default=False)
    trackpad_check = fields.Boolean(string='TrackPad', default=False)
    track_point_check = fields.Boolean(string='TrackPoint', default=False)
    camera_check = fields.Boolean(string='Camera', default=False)
    speakers_check = fields.Boolean(string='Speaker', default=False)
    face_check = fields.Boolean(string='Face Recognition', default=False)
    cd_check = fields.Boolean(string='CD Drive', default=False)
    sc_card_check = fields.Boolean(string='SC Card', default=False)
    fan_check = fields.Boolean(string='Fan', default=False)
    monitor = fields.Boolean(string='Monitor', default=False)
    keyboard = fields.Boolean(string='Keyboard', default=False)
    disposal_reason = fields.Selection([('faulty', 'Faulty'), ('sold', 'Sold')], string='Disposal Reason')
    remarks = fields.Text(string='Additional Remarks')
    sold_to = fields.Char(string='Sold To')

    def send_issuance_email(self):
        template = self.env.ref('asset-management.mail_template_main')
        email_body = f'Dear {self.issued_to.name} ,<br>' \
                     f'Kindly note that IT Asset ( {self.name} )' \
                     f' has been issued to you.<br> ' \
                     f'Your are request to provide a signature on the transfer record to accept the asset.<br> ' \
                     f'Make sure to take good care of the asset.' \
                     f'<br>Kind regards' \
                     f'<br> Nationwide IT'
        template.write({'email_to': self.issued_to.work_email, 'subject': f'IT Asset Issuance',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

        # Create a message in the chatter
        self.message_post(body=email_body, subject=f'IT Asset Issuance')

    @api.model
    def _default_picking_type(self):
        type_obj = self.env['stock.picking.type']
        company_id = self.env.context.get('company_id') or self.env.user.company_id.id
        types = type_obj.search([('code', '=', 'internal'), ('sequence_code', '=', "IT/ASS/OUT")])
        if not types:
            types = type_obj.search([('code', '=', 'incoming'), ('warehouse_id', '=', False)])
        return types[:1]

    @api.model
    def source_type(self):
        type_obj = self.env['stock.location']
        types = type_obj.search([('name', '=', self.issued_to.name), ('usage', '=', 'internal')])
        return types[:1]

    @api.model
    def warehouse_stock(self):
        type_obj = self.env['stock.location']
        types = type_obj.search([('name', '=', 'Stock'), ('usage', '=', 'internal')])
        return types[:1]

    @api.model
    def get_source_location(self):
        type_obj = self.env['stock.location']
        types = type_obj.search([('name', '=', 'IT Asset Purchase'), ('usage', '=', 'incoming')])
        return types[:1]

    @api.model
    def compute_uom(self):
        box = self.env['uom.uom'].search([('name', '=', 'Units')])
        if box:
            return box.id

    # ---------Returning an asset to stork---------
    def action_return(self):
        self.state = 'inventory'

    # ------------------Asset Issuance---------------------
    # ------Creating an employee location-------

    # @api.depends('issued_to')
    # @api.onchange('issued_to')
    # def create_destination_loc(self):
    #     emp_location = self.env['stock.location'].search([('name', '=', self.issued_to.name)])
    #     if not emp_location:
    #         print('creating')
    #         parent = self.env['stock.location'].search([('name', '=', 'IT Assets'), ('usage', '=', 'view')])
    #         self.env['stock.location'].create({
    #             'location_id': parent.id,
    #             'name': self.issued_to.name,
    #             'usage': 'internal',
    #             'scrap_location': False,
    #             'return_location': False,
    #         })
    #     else:
    #         print('The location exist')

    def asset_issuance(self):
        self.state = 'issued'
        # self.create_destination_loc()
        emp_location = self.env['stock.location'].search([('name', '=', 'Employees Requisition')])
        origin_location = self.env['stock.location'].search([('name', '=', 'IT Inventory')])
        created_pickings = self.env['stock.picking']
        for issuance in self:
            stock_picking = self.env['stock.picking'].create({
                'picking_type_id': self.picking_type_id.id,
                'location_id': origin_location.id,
                'location_dest_id': emp_location.id,
                'origin': self.asset_number,
                # 'employee_name': self.issued_to.name,
                'IT_asset_relation': self.id,

            })
            print('Picking is set')
            for item in self:
                stock_move = self.env['stock.move'].create({
                    'name': item.product_issued.name,
                    'product_id': self.product_issued.id,
                    'product_uom_qty': 1,
                    'product_uom': self.uom_id.id,
                    'location_id': origin_location.id,
                    'location_dest_id': emp_location.id,
                    'picking_id': stock_picking.id,

                })
                print('stock is set')

            # Associate the created transfer with the issuance record
            # issuance.write({
            #     'transfer_id': stock_picking.id
            # })

            stock_picking.action_confirm()
            created_pickings += stock_picking  # Keep track of created pickings
            self.send_issuance_email()
            self.action_open_transfer()

        return created_pickings

    # ------------View And Sign asset Transfer ----------------
    def action_open_transfer(self):
        self.ensure_one()
        return {
            'name': 'IT Asset Issuance',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form,kanban',
            'res_model': 'stock.picking',
            'domain': [('IT_asset_relation', '=', self.id)],
        }

    # ---------------------------------------------------
    # Asset Check
    # ----------------------------------------------------

    def asset_checklist(self):
        self.write({'maintenance_date': (datetime.now() + timedelta(days=6 * 30)).strftime('%Y-%m-%d')})
        self.write({'warranty_expiry': (datetime.now() + timedelta(days=self.warranty * 30)).strftime('%Y-%m-%d')})
        # Creating the record
        for port in self:
            doc_vals = {
                'usb': port.usb,
                'usb_c': port.usb_c,
                'vga': port.vga,
                'display': port.display,
                'hdmi': port.hdmi,
                'dvi': port.dvi,
                'power': port.power,
                'serial_number': port.serial_number,
                'ethernet_port': port.ethernet_port,
            }
            bus = self.env['port.check'].create(doc_vals)
            if self.net_card:
                bus.net_available = 'yes'
            if self.bluetooth:
                bus.bluetooth_available = 'yes'
            if self.fingerprint:
                bus.fingerprint_available = 'yes'
            if self.headphone:
                bus.headphone_available = 'yes'
            if self.trackpad:
                bus.trackpad_available = 'yes'
            if self.track_point:
                bus.track_point_available = 'yes'
            if self.camera:
                bus.camera_available = 'yes'
            if self.speakers:
                bus.speakers_available = 'yes'
            if self.face:
                bus.face_available = 'yes'
            if self.cd:
                bus.cd_available = 'yes'
            if self.sc_card:
                bus.sc_card_available = 'yes'
            if self.fan:
                bus.fan_available = 'yes'

        self.ensure_one()
        # Open the form view for USB checks
        print('opening')
        return {
            'name': 'Port Check',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'port.check',
            'view_id': self.env.ref('asset-management.asset_port_check').id,
            'target': 'new',
            'res_id': bus.id,
        }

    def warranty_check(self):
        note = self.search([
            ('warranty_expiry', '<', fields.Date.today()),
            ('warranty_status', '=', True)
        ])
        for w_expiry in note:
            w_expiry.warranty_status = False

            template = self.env.ref('asset-management.mail_template_main')
            email_body = f'Dear IT Team ,<br>' \
                         f'Kindly note warranty IT Asset ( {w_expiry.name} )' \
                         f' has expired.<br> ' \
                         f'<br>Kind regards' \
                         f'<br> Nationwide IT'
            template.write({'email_from': 'info@neiltd.com', 'email_to': 'info@neiltd.com',
                            'subject': f'IT Asset Warrant Outdated',
                            'body_html': email_body})

            # Send the email
            template.send_mail(w_expiry.id, force_send=True)

    def submit_registration(self):
        self.asset_checked = 'e'
        self.state = 'p_reg'
        template = self.env.ref('asset-management.mail_template_main')
        dep = self.env['hr.department'].search([('name', '=', 'IT & ERP')])
        email_body = f'To {dep.manager_id.name} ,<br>' \
                     f'Kindly note that an  IT asset ( {self.name} )' \
                     f'registered by IT assistant has been sent to you for approval.<br>' \
                     f'Click the link below to view the asset<br>' \
                     f'https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=asset.item' \
                     f'<br>Kind regards' \
                     f'<br> Nationwide IT'
        template.write({'email_to': dep.manager_id.work_email,
                        'subject': f'IT Asset Registration Request',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

    def reject_registration(self):
        self.asset_checked = 'no'
        self.state = 'new'
        template = self.env.ref('asset-management.mail_template_main')
        email_body = f'To IT Assistant,<br>' \
                     f'Kindly note that an  IT asset ( {self.name} )' \
                     f'you registered has been rejected by HOD .<br>' \
                     f'Click the link below to view the asset and make the required adjustments<br>' \
                     f'https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=asset.item' \
                     f'<br>Kind regards' \
                     f'<br> Nationwide IT'
        template.write({'email_to': 'info@neiltd.com',
                        'subject': f'Asset Registration Rejected',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)

    def do_update(self):
        self.linked_ids.write({'status': 'closed'})
        self.peripherals_ids.write({'status': 'closed'})
        self.peripherals_ids.write({'parent_asset': self.serial_number})
        self.component_ids.write({'status': 'closed'})
        self.component_ids.write({'parent_asset': self.serial_number})

    def approve_registration(self):
        print('processing approval')
        self.linked_ids.write({'status': 'closed'})
        self.peripherals_ids.write({'status': 'closed'})
        self.peripherals_ids.write({'parent_asset': self.serial_number})
        self.component_ids.write({'status': 'closed'})
        self.component_ids.write({'parent_asset': self.serial_number})
        to_update = self.env['product.template'].search([('name', '=', self.product_issued.name)])
        to_update.write({'default_code': self.serial_number})
        to_update.write({'standard_price': self.price})
        if self.asset_category == 'Monitor' or self.asset_category == 'UPS':
            print('This Is a related asset')
            self.state = 'inventory'
            for product_item in self:
                product_value = {
                    'name': product_item.name,
                    'serial_no': product_item.serial_number,
                    'asset_category': product_item.asset_category,
                }
                self.env['linked.asset'].create(product_value)

        else:
            print('This is a parent asset')
            self.state = 'inventory'
            for product_item in self:
                template = self.env.ref('asset-management.mail_template_main')
                email_body = f'To IT Assistant,<br>' \
                             f'Kindly note that an  IT asset ( {product_item.name} )' \
                             f'you registered has been Approved by HOD .<br>' \
                             f'Click the link below to view the asset<br>' \
                             f'https://odoo.nationwidegroup.co.ke/web#id={self.id}&amp;view_type=form&amp;model=asset.item' \
                             f'<br>Kind regards' \
                             f'<br> Nationwide IT'
                template.write({'email_to': 'info@neiltd.com',
                                'subject': f'Asset Registration Approved',
                                'body_html': email_body})

                # Send the email
                template.send_mail(self.id, force_send=True)

    # ------------
    # preventive_maintenance

    # Reminders

    def send_reminder_and_update(self):
        note = self.search([
            ('maintenance_date', '<=', fields.Date.today() + timedelta(days=7)),
            ('state', 'in', ['p_reg', 'inventory', 'issued'])
        ])
        for notes in note:
            print([notes.name, ])
            note.maintenance_status = 'coming'

            template = self.env.ref('asset-management.mail_template_main')
            email_body = f'Dear {notes.issued_to.name} ,<br>' \
                         f'Kindly note that your IT Asset ( {notes.name} )' \
                         f' has an upcoming asset maintenance.<br> ' \
                         f'The deadline for maintenance is set to be on {notes.maintenance_date}.<br> ' \
                         f'Please submit the device in question to IT on or before the said date' \
                         f'to avoid any inconveniences.<br>' \
                         f'<b>NB: Your account may be locked if the asset is not availed to IT for maintenance</b>' \
                         f'<br>Kind regards' \
                         f'<br> Nationwide IT'
            template.write({'email_from': 'info@neiltd.com', 'email_to': notes.issued_to.work_email,
                            'email_cc': 'info@neiltd.com',
                            'subject': f'Upcoming IT Asset Maintenance',
                            'body_html': email_body})
            print('Email sent')

            # Send the email
            template.send_mail(notes.id, force_send=True)
            print('Posting to chatter')

            # Create a message in the chatter
            # self.message_post(body=email_body, subject=f'Upcoming IT Asset Maintenance')

    def preventive_maintenance(self):
        chick = self.env['preventive.maintenance'].search([('serial_number', '=', self.serial_number),
                                                           ('state', 'in', ['one', 'four', 'tow', 'three', 'five'])])
        if chick:
            return {
                'name': 'Preventive Maintenance',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'preventive.maintenance',
                'res_id': chick.id,
                'view_id': self.env.ref('asset-management.preventive_maintenance_form').id,
            }
        else:
            print('Creating')
            for prev_maintenance in self:
                doc_vals = {
                    'name': prev_maintenance.name,
                    'image': prev_maintenance.image,
                    'asset_category': prev_maintenance.asset_category,
                    'model': prev_maintenance.model,
                    'manufacturer': prev_maintenance.manufacturer,
                    'serial_number': prev_maintenance.serial_number,
                    'maintenance_date': prev_maintenance.maintenance_date,
                    'usb': prev_maintenance.usb,
                    'usb_c': prev_maintenance.usb_c,
                    'ethernet_port': prev_maintenance.ethernet_port,
                    'vga': prev_maintenance.vga,
                    'display': prev_maintenance.display,
                    'hdmi': prev_maintenance.hdmi,
                    'dvi': prev_maintenance.dvi,
                    'power': prev_maintenance.power,
                }
                preventive_maintenance = self.env['preventive.maintenance'].create(doc_vals)
                print("doc created")

                self.ensure_one()
                return {
                    'name': 'Preventive Maintenance',
                    'type': 'ir.actions.act_window',
                    'view_mode': 'form',
                    'res_model': 'preventive.maintenance',
                    'res_id': preventive_maintenance.id,
                    'view_id': self.env.ref('asset-management.preventive_maintenance_form').id,
                }

    def preventive_maintenance_hist(self):
        self.ensure_one()
        return {
            'name': 'Preventive Maintenance',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'preventive.maintenance',
            'domain': [('serial_number', '=', self.serial_number)],
            'context': {
                'search_default_pending_maintenance_approval': 1
            },
        }

    @api.constrains('state', 'issued_to')
    def _check_issued_by_required(self):
        for record in self:
            if record.state == 'issued' and not record.issued_to:
                raise ValidationError("Please input the name of employee issued to.")

    def action_dispose(self):
        self.ensure_one()
        return {
            'name': 'Preventive Maintenance',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dispose.asset',
            'target': 'new',
            'view_id': self.env.ref('asset-management.dispose_main_asset_form').id,
            'context': {
                'it_asset_id': self.id,
            },
        }

    def name_get(self):
        result = []
        for record in self:
            name = record.form_factor.name
            result.append((record.id, name))
        return result


# -----------------------------------------------------------------
# Peripherals
# ------------------------------------------------------------------


class AssignedPeripherals(models.Model):
    _name = "peripherals"
    _description = 'Peripheral Assets Model'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    asset_category_peripheral = fields.Many2one('selection.items', string='Asset Category',
                                                domain="[('field_type', '=', 'peripheral_it')]")
    manufacturer = fields.Char(string="Manufacturer")
    model = fields.Char('Model')
    asset_name = fields.Many2one('product.product', string='Peripheral Name', required=True,
                                 domain="[('categ_id.name', '=', 'Peripheral Assets'),"
                                        " ('default_code', '=', False)]")
    serial_number = fields.Char(string="Serial Number")
    size = fields.Char(string="Size")
    purchase_date = fields.Date('Purchase Date')
    requisition_no = fields.Many2one('purchase.order', string='LPO Number')
    price = fields.Char("Price (+ VAT)")
    per_image = fields.Binary(string='Image', attachment=True, store=True)
    parent_asset_item = fields.Many2one('asset.item', string='Peripherals')
    parent_asset_big = fields.Many2one('preventive.maintenance', 'peripherals_related')
    # parent_asset = fields.Char('Parent Asset', related='parent_asset_item.serial_number')
    parent_asset = fields.Char('Parent Asset')
    filter = fields.Char('filter')
    peripheral_condition = fields.Selection([('new', '---'), ('working', 'Good Condition'),
                                             ('faulty', 'Faulty')]
                                            , default='new', string='Component Condition')
    preventive = fields.Selection([('on', '---'), ('done', 'Done')], deafult='on')
    need_check = fields.Selection([('no', 'Okey'), ('yes', 'Check')])
    status = fields.Selection([('open', 'Open'), ('closed', 'Closed')], default='open')
    issue_status = fields.Selection([('in_inventory', 'Inventory'), ('issued', 'Issued'),
                                     ('disposed', 'Disposed')], default='in_inventory')
    disposal_reason = fields.Selection([('faulty', 'Faulty'), ('sold', 'Sold')], string='Disposal Reason')
    remarks = fields.Text(string='Additional Remarks')
    sold_to = fields.Char(string='Sold To')

    @api.depends('requisition_no', 'asset_name')
    @api.onchange('requisition_no', 'asset_name')
    def compute_the_price_date(self):
        if self.requisition_no and self.asset_name:
            self.purchase_date = self.requisition_no.date_order
            my_asset = self.requisition_no.order_line.search([('product_id', '=', self.asset_name.id)])
            if my_asset:
                self.price = my_asset.price_unit

    def return_peripheral(self):
        self.issue_status = 'in_inventory'

    @api.model
    def create(self, vals):
        record = super(AssignedPeripherals, self).create(vals)
        record.update_record_details()
        return record

    def update_record_details(self):
        asset = self.env['product.product'].search([('name', '=', self.asset_name.name)])
        asset.default_code = self.serial_number

    def trial(self):
        self.peripheral_condition = 'working'
        func = self.env['asset.item']
        asset_p = func.search([('serial_number', '=', self.parent_asset)])
        print([asset_p.serial_number])
        related_peripherals = self.env['peripherals'].search([('parent_asset', '=', asset_p.serial_number),
                                                              ('preventive', '=', 'on')])
        if any(per.peripheral_condition == 'new' for per in related_peripherals):
            print('sad story')
        else:
            item_id = self.env['preventive.maintenance'].search([('state', '=', 'four')])
            print('Johny you have some issue here')
            print(item_id.state)
            print(item_id.name)
            print('hey john dont be sad')
            return {
                'name': 'Preventive Maintenance',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'preventive.maintenance',
                'res_id': item_id.id,
                'target': 'new',
                # 'view_id': self.env.ref('asset-management.asset_port_check').id,
            }

    def damaged(self):
        self.peripheral_condition = 'faulty'
        car = self.env['preventive.maintenance'].search([('state', '=', 'four')])
        car.peripheral_state = 'faulty'
        func = self.env['asset.item']
        asset_product = func.search([('serial_number', '=', self.parent_asset)])
        related_per = self.env['peripherals'].search([('parent_asset', '=', asset_product.serial_number),
                                                      ('preventive', '=', 'on')])
        if any(per.peripheral_condition == 'new' for per in related_per):
            print('sad story')
        else:
            item_id = self.env['preventive.maintenance'].search([('state', '=', 'four')])
            print('hey john dont be sad')
            return {
                'name': 'Preventive Maintenance',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'preventive.maintenance',
                'res_id': item_id.id,
                'target': 'new',
                # 'view_id': self.env.ref('asset-management.asset_port_check').id,
            }

    def name_get(self):
        result = []
        for record in self:
            name = record.asset_category_peripheral.name
            result.append((record.id, name))
        return result

    def attention_needed(self):
        jim = self.env['preventive.maintenance'].search([('serial_number', '=', self.parent_asset),
                                                         ('peripheral_state', '=', 'faulty')])
        template = self.env.ref('asset-management.mail_template_main')
        email_body = f'To IT Team,<br>' \
                     f'Kindly note that an  IT asset ( {jim.name} )' \
                     f'had a peripheral asset {self.asset_category_peripheral} ' \
                     f'that is not in good condition.<br>' \
                     f'Kindly take an immediate action <br>' \
                     f'<br>Kind regards' \
                     f'<br> Nationwide IT'
        template.write({'email_to': 'info@neiltd.com',
                        'subject': f'Peripheral Asset Report',
                        'body_html': email_body})

        # Send the email
        template.send_mail(self.id, force_send=True)
        jim = self.env['preventive.maintenance'].search([('serial_number', '=', self.parent_asset),
                                                         ('peripheral_state', '=', 'faulty')])
        jim.peripheral_state = 'check'
        self.need_check = 'no'
        print('send an email')
        hun = self.env['peripherals'].search([('peripheral_condition', '=', 'faulty'),
                                              ('parent_asset', '=', self.parent_asset)])
        if any(per.need_check == 'yes' for per in hun):
            print('sad story')
        else:
            item_id = self.env['preventive.maintenance'].search([('state', '=', 'six')])
            print('hey john dont be sad')
            return {
                'name': 'Preventive Maintenance',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'preventive.maintenance',
                'res_id': item_id.id,
                'target': 'new',
                # 'view_id': self.env.ref('asset-management.asset_port_check').id,
            }

    def ignore(self):
        print('start')
        self.peripheral_condition = 'working'
        jim = self.env['preventive.maintenance'].search([('serial_number', '=', self.parent_asset),
                                                         ('peripheral_state', '=', 'faulty')])
        print('search done')
        jim.peripheral_state = 'check'
        self.need_check = 'no'
        hun = self.env['peripherals'].search([('peripheral_condition', '=', 'faulty')])
        if any(john.need_check == 'yes' for john in hun):
            print('sad story')
        else:
            item_id = self.env['preventive.maintenance'].search([('state', '=', 'six')])
            print('hey john dont be sad')
            return {
                'name': 'Preventive Maintenance',
                'type': 'ir.actions.act_window',
                'view_mode': 'form',
                'res_model': 'preventive.maintenance',
                'res_id': item_id.id,
                # 'target': 'new',
                # 'view_id': self.env.ref('asset-management.asset_port_check').id,
            }

    def issue_peripheral(self):
        self.issue_status = 'issued'
        print(self.parent_asset)
        main = self.env['asset.item'].search([('serial_number', '=', self.parent_asset)])
        picking = self.env['stock.picking.type'].search([('name', '=', 'Peripheral Asset Issuance'),
                                                         ('sequence_code', '=', 'IT/PER/OUT')])
        picking_source = self.env['stock.location'].search([('name', '=', 'IT Inventory')])
        final = self.env['stock.location'].search([('name', '=', 'Employees Requisition')])
        stock_picking = self.env['stock.picking'].create({
            'picking_type_id': picking.id,
            'location_id': picking_source.id,
            'location_dest_id': final.id,
            'origin': 'IT Inventory',
            'peripheral_asset': self.id
        })
        for record in self:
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

    def return_asset(self):
        self.issue_status = 'in_inventory'

    def action_dispose(self):
        self.ensure_one()
        return {
            'name': 'Preventive Maintenance',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'dispose.asset',
            'target': 'new',
            'view_id': self.env.ref('asset-management.dispose_asset_form').id,
            'context': {
                'asset_id': self.id,
            },
        }

    def faulty_asset(self):
        self.issue_status = 'disposed'

    def open_disposal_transfer(self):
        self.ensure_one()
        return {
            'name': 'Peripheral Asset Disposal',
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form,kanban',
            'res_model': 'stock.picking',
            'domain': [('peripheral_asset', '=', self.id)],
        }


class HrEmployee(models.Model):
    _inherit = 'stock.picking'

    IT_asset_relation = fields.Float(string="Connection", invisible=True)
    peripheral_asset = fields.Float(string="Peripheral Connection", invisible=True)