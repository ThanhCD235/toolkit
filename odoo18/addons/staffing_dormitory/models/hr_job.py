# -*- coding: utf-8 -*-
from odoo import models, fields

class HrJob(models.Model):
    _inherit = 'hr.job'

    client_company_id = fields.Many2one(
        'res.partner', 
        string='Client Company', 
        help='The client company that ordered this recruitment demand.',
        domain="[('is_company', '=', True)]"
    )
