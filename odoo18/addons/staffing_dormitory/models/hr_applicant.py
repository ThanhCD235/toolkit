# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class HrApplicant(models.Model):
    _inherit = 'hr.applicant'

    client_company_id = fields.Many2one(
        related='job_id.client_company_id', 
        string='Client Company',
        store=True,
        readonly=True
    )
    
    applicant_gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female')
    ], string='Gender')

    selected_dorm_id = fields.Many2one(
        'dorm.area', 
        string='Preferred Dormitory Area',
        help="Nearest dormitory area based on job location."
    )
    
    room_id = fields.Many2one(
        'dorm.room', 
        string='Allocated Room',
        domain="[('area_id', '=', selected_dorm_id), ('status', '!=', 'full')]"
    )
    
    dorm_history_ids = fields.One2many(
        'dorm.history', 
        'applicant_id', 
        string='Dormitory History'
    )

    @api.constrains('room_id', 'applicant_gender')
    def _check_room_gender(self):
        for applicant in self:
            if applicant.room_id and applicant.applicant_gender:
                if applicant.room_id.gender != 'mixed' and applicant.room_id.gender != applicant.applicant_gender:
                    raise ValidationError(_(
                        "Gender mismatch: Cannot assign a %s applicant to a %s room."
                    ) % (applicant.applicant_gender, applicant.room_id.gender))

    def write(self, vals):
        # We need to track changes before writing to the database
        # Find which records are actually changing their room_id
        room_changes = {}
        if 'room_id' in vals:
            for applicant in self:
                if applicant.room_id.id != vals.get('room_id'):
                    room_changes[applicant.id] = {
                        'old_room_id': applicant.room_id.id,
                        'new_room_id': vals.get('room_id')
                    }
        
        # Proceed with normal write
        res = super(HrApplicant, self).write(vals)
        
        # Process post-write history logging
        for applicant_id, changes in room_changes.items():
            applicant = self.env['hr.applicant'].browse(applicant_id)
            old_room_id = changes['old_room_id']
            new_room_id = changes['new_room_id']
            
            # Close active history if switching rooms or moving out
            if old_room_id:
                active_history = self.env['dorm.history'].search([
                    ('applicant_id', '=', applicant.id),
                    ('room_id', '=', old_room_id),
                    ('check_out_date', '=', False)
                ], limit=1)
                
                if active_history:
                    active_history.check_out_date = fields.Datetime.now()
            
            # Create new history log if moving into a new room
            if new_room_id:
                self.env['dorm.history'].create({
                    'applicant_id': applicant.id,
                    'room_id': new_room_id,
                    'check_in_date': fields.Datetime.now()
                })
                
        return res
