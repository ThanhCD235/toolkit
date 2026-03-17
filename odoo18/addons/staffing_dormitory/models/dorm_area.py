# -*- coding: utf-8 -*-
from odoo import models, fields

class DormArea(models.Model):
    _name = 'dorm.area'
    _description = 'Dormitory Area'

    name = fields.Char(string='Area Name', required=True)
    description = fields.Text(string='Description')
    room_ids = fields.One2many('dorm.room', 'area_id', string='Rooms')
