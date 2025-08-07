odoo.define('ppe-management.custom_signature_widget', function (require) {
    'use strict';

    var basic_fields = require('web.basic_fields');
    var registry = require('web.field_registry');

    var SignatureField = basic_fields.FieldBinary.extend({
        template: 'your_module_name.signature_field',
    });

    registry.add('signature', SignatureField);

    return SignatureField;
});
