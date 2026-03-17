# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError

class MassRoomAllocation(models.TransientModel):
    _name = 'mass.room.allocation'
    _description = 'Mass Room Allocation Wizard'

    area_id = fields.Many2one('dorm.area', string='Dormitory Area', required=True)
    gender_filter = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('mixed', 'Mixed')
    ], string='Filter by Gender', default='male', required=True)
    
    check_in_time = fields.Datetime(string='Check-In Time', default=fields.Datetime.now, required=True)
    
    applicant_ids = fields.Many2many(
        'hr.applicant', 
        string='Applicants to Allocate',
        domain="[('selected_dorm_id', '=', area_id), ('room_id', '=', False), ('applicant_gender', '=', gender_filter)]"
    )

    def action_allocate_rooms(self):
        if not self.applicant_ids:
            raise UserError(_("No applicants selected for allocation."))

        # Find available rooms in the selected area matching the gender
        # A mixed room can optionally be used by either, but for strictness we match the gender tag first
        available_rooms = self.env['dorm.room'].search([
            ('area_id', '=', self.area_id.id),
            ('status', '!=', 'full'),
            ('gender', 'in', [self.gender_filter, 'mixed'])
        ], order='seats_available desc')

        if not available_rooms:
            raise UserError(_("No available rooms found in this area for the selected gender."))

        unallocated_applicants = list(self.applicant_ids)
        allocated_count = 0

        for room in available_rooms:
            while room.seats_available > 0 and unallocated_applicants:
                applicant = unallocated_applicants.pop(0)
                
                # Assign the room, which will trigger the history log in the override
                applicant.room_id = room.id
                
                # We also need to ensure the check-in time of the history log is what the wizard specified.
                # Since the model override automatically defaults to `fields.Datetime.now`,
                # we update the newly created active log with the wizard's custom datetime.
                latest_history = self.env['dorm.history'].search([
                    ('applicant_id', '=', applicant.id),
                    ('room_id', '=', room.id),
                    ('status', '=', 'active')
                ], limit=1, order='create_date desc')
                
                if latest_history:
                    latest_history.check_in_date = self.check_in_time
                    
                allocated_count += 1

        if unallocated_applicants:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Partial Success'),
                    'message': _('Allocated %s applicants. %s applicants remain unallocated due to lack of space.') % (allocated_count, len(unallocated_applicants)),
                    'sticky': False,
                    'type': 'warning',
                }
            }
        else:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Success'),
                    'message': _('Successfully allocated all %s applicants.') % allocated_count,
                    'sticky': False,
                    'type': 'success',
                }
            }
