{
    'name': 'LPMS Access Application',
    'version': '17.0.1.0.0',
    'summary': 'Logic Placement Management System Access Application Flow',
    'description': """
        Handles the application and approval flow for students accessing LPMS.
        - Student Application Portal
        - Backend Eligibility Verification (Phone Number Match)
        - Placement Officer Approval
        - Auto User Creation & Email Notification
    """,
    'author': 'Ajesh',
    'depends': ['base', 'mail', 'openeducat_core', 'logic_base_17', 'custom_leads'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'security/ir_rule.xml',
        'data/mail_template_data.xml',
        'views/access_application_views.xml',
        'views/job_opening_views.xml',
        'views/job_application_views.xml',
        'views/employer_views.xml',
        'views/link_views.xml',
        'data/link_data.xml',
        'views/portal_templates.xml',
        'views/learning_video_views.xml',
        'views/learning_material_views.xml',
        'views/course_result_views.xml',
        'views/employer_views.xml',
        'wizard/assign_test_link_wizard_views.xml',
        'views/portal_templates.xml',
    ],

    'assets': {
        'web.assets_frontend': [
            'logic_lpms/static/src/css/dashboard.css',
            'logic_lpms/static/src/js/lpms_portal.js',
        ],

    },
    'application': True,
    'license': 'LGPL-3',
}
