# -*- coding: utf-8 -*-
{
    'name': 'Staffing & Dormitory Management',
    'version': '18.0.1.0.0',
    'category': 'Human Resources/Recruitment',
    'summary': 'Manage Staffing Agency workflows and Dormitory allocations for applicants.',
    'description': """
        Staffing & Dormitory System
        ===========================
        - Manage Recruitment Orders for Client Companies.
        - Manage Dormitory Areas and Rooms (Capacity, Gender rules).
        - Track Applicant's Dormitory History.
        - Mass allocation of Applicants to Dormitory Rooms.
    """,
    'author': 'Your Company',
    'depends': ['hr_recruitment'],
    'data': [
        'security/ir.model.access.csv',
        'data/recruitment_stages.xml',
        'views/dorm_area_views.xml',
        'views/dorm_room_views.xml',
        'views/dorm_history_views.xml',
        'views/hr_job_views.xml',
        'views/hr_applicant_views.xml',
        'views/dorm_waiting_list_views.xml',
        'wizard/mass_room_allocation_views.xml',
        'wizard/mass_area_assignment_views.xml',
        'views/dorm_menu.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
