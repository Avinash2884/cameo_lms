from odoo import models, fields

class NurseSchedule(models.Model):
    _name = 'nurse.schedule'
    _description = 'Nurse Schedule'

    name = fields.Char(string="Title", required=True)
    course_id = fields.Many2one('slide.channel', string="Course")
    department_id = fields.Many2one('hr.department', string="Department")
    user_ids = fields.Many2many('res.users', string="Assignees")
    start_date = fields.Datetime(string="Start Date", required=True)
    end_date = fields.Datetime(string="End Date", required=True)
