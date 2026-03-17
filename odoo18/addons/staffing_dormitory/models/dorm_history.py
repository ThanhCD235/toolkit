from odoo import models, fields, api

class DormHistory(models.Model):
    _name = 'dorm.history'
    _description = 'Dormitory Allocation History'
    _order = 'check_in_date desc'

    applicant_id = fields.Many2one('hr.applicant', string='Applicant', required=True, ondelete='cascade')
    room_id = fields.Many2one('dorm.room', string='Room', required=True)
    area_id = fields.Many2one('dorm.area', related='room_id.area_id', string='Dorm Area', store=True)
    
    check_in_date = fields.Datetime(string='Check-In Time', required=True, default=fields.Datetime.now)
    check_out_date = fields.Datetime(string='Check-Out Time')
    
    status = fields.Selection([
        ('active', 'Active'),
        ('closed', 'Closed')
    ], string='Status', compute='_compute_status', store=True)

    @api.depends('check_out_date')
    def _compute_status(self):
        for history in self:
            if history.check_out_date:
                history.status = 'closed'
            else:
                history.status = 'active'
