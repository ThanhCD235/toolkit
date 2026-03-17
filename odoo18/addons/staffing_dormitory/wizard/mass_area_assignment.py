# -*- coding: utf-8 -*-
from odoo import models, fields, _
from odoo.exceptions import UserError

class MassAreaAssignment(models.TransientModel):
    _name = 'mass.area.assignment'
    _description = 'Mass Area Assignment Wizard'

    area_id = fields.Many2one('dorm.area', string='Target Dormitory Area', required=True)
    applicant_ids = fields.Many2many(
        'hr.applicant', 
        string='Applicants to Assign',
        domain="[('selected_dorm_id', '=', False)]"
    )

    def action_assign_area(self):
        if not self.applicant_ids:
            raise UserError(_("No applicants selected for assignment."))
        
        # Assign the selected dorm area to all selected applicants
        self.applicant_ids.write({'selected_dorm_id': self.area_id.id})
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Success'),
                'message': _('Successfully assigned %s applicants to %s.') % (len(self.applicant_ids), self.area_id.name),
                'sticky': False,
                'type': 'success',
            }
        }
