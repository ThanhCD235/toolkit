# -*- coding: utf-8 -*-
from odoo import models, fields, api, _

class DormRoom(models.Model):
    _name = 'dorm.room'
    _description = 'Dormitory Room'

    name = fields.Char(string='Room Number', required=True)
    area_id = fields.Many2one('dorm.area', string='Dormitory Area', required=True, ondelete='cascade')
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('mixed', 'Mixed')
    ], string='Room Gender Tag', required=True, default='male')
    
    capacity = fields.Integer(string='Capacity', default=4, required=True)
    occupancy = fields.Integer(string='Current Occupancy', compute='_compute_occupancy', store=True)
    seats_available = fields.Integer(string='Seats Available', compute='_compute_occupancy', store=True)
    
    status = fields.Selection([
        ('empty', 'Empty'),
        ('partial', 'Partial'),
        ('full', 'Full')
    ], string='Status', compute='_compute_occupancy', store=True)

    applicant_ids = fields.One2many(
        'hr.applicant', 
        'room_id', 
        string='Current Occupants'
    )

    @api.depends('applicant_ids', 'capacity')
    def _compute_occupancy(self):
        for room in self:
            occupants_count = len(room.applicant_ids)
            room.occupancy = occupants_count
            room.seats_available = room.capacity - occupants_count
            
            if occupants_count == 0:
                room.status = 'empty'
            elif occupants_count >= room.capacity:
                room.status = 'full'
            else:
                room.status = 'partial'
