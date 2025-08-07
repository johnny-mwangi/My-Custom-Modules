from odoo import models, fields, api


class YourModel(models.Model):
    _name = 'dynamic.fields'

    dynamic_field_prefix = fields.Char(string="Dynamic Field Prefix")


    @api.model
    def fields_view_get(self, view_id=None, view_type='form', toolbar=False, submenu=False):
        result = super(YourModel, self).fields_view_get(
            view_id=view_id, view_type=view_type, toolbar=toolbar, submenu=submenu
        )

        if view_type == 'form':
            dynamic_field_prefix = self.dynamic_field_prefix or 'Dynamic_Field_'

            # Create dynamic fields based on the prefix
            for i in range(1, 6):  # Creating 5 dynamic fields as an example
                field_name = f"{dynamic_field_prefix}{i}"
                result['fields'][field_name] = {
                    'string': f'Dynamic Field {i}',
                    'type': 'char',
                }

        return result
