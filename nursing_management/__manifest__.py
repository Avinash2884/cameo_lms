{
    'name': 'Nursing Management',
    'version': '1.0.0',
    'summary': 'Nursing Learning Management System',
    'category': 'Education',
    'depends': ['base', 'website_slides', 'hr','planning','helpdesk','mail','survey'],
    'data': [
        'security/nurse_security.xml',
        'security/ir.model.access.csv',
        'views/slide_channel_views.xml',
        'views/assigned_module_views.xml',
        'views/mandatory_courses_views.xml',
        'views/slide_channel_views.xml',
        'views/learning_path_views.xml',
        'views/last_quiz_result.xml',
        'wizard/course_access_request_wizard.xml',
        'views/menus.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'nursing_management/static/lib/chartjs/chart.umd.js',
            'nursing_management/static/lib/fullcalendar/fullcalendar-6.1.20/dist/index.global.js',
            'nursing_management/static/lib/fullcalendar/fullcalendar-6.1.20/dist/index.global.min.js',
            "nursing_management/static/src/css/nursing_dashboard.css",
            'nursing_management/static/src/js/nursing_dashboard.js',
            'nursing_management/static/src/xml/nursing_dashboard.xml',
            'nursing_management/static/src/js/onboarding_dashboard.js',
            'nursing_management/static/src/xml/onboarding_dashboard.xml',
            "nursing_management/static/src/css/nurse_dashboard.css",
            "nursing_management/static/src/css/nurse_lesson.css",
            'nursing_management/static/src/js/nurse_dashboard.js',
            'nursing_management/static/src/xml/nurse_dashboard.xml',
            'nursing_management/static/src/xml/nurse_lesson.xml',
            'nursing_management/static/src/xml/nurse_quiz.xml',
            "nursing_management/static/src/css/nurse_quiz.css",
            "nursing_management/static/src/css/nurse_end_shift.css",
            'nursing_management/static/src/xml/nurse_end_shift.xml',
            "nursing_management/static/src/css/nurse_resume_course.css",
            'nursing_management/static/src/xml/nurse_resume_course.xml',

        ],
    },



    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
