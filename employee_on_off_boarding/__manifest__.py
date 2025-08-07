{
    "name": "Employee Onboarding & Offboarding",
    "version": "17.0.1.0.1",
    "license": "LGPL-3",
    "summary": "Employee On & Off Boarding Application",
    "author": "John Mwangi",
    "website": "https://odoo.neiltd.com",
    "depends": [
        'hr',
        'mail',
    ],
    "data": [
        'security/ir.model.access.csv',
        'views/hr_inheritance.xml',
        'views/on_boarding.xml',
        'views/onboarding_checklist.xml',
        'views/department_checklist_menu.xml',
        'views/offboarding_process.xml',
        'views/employee_offboarding_checklist.xml',
        'data/exit_interview_form.xml',
        'data/mail_template.xml',

    ],
    "installable": True,
    "application": True,
'assets': {
    'web.assets_backend': [
        'employee_on_off_boarding/static/src/css/custom_tree_style.css',
    ],
},
}
