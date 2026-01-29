from odoo import models, fields, api , _


class LearningPath(models.Model):
    _name = 'learning.path'
    _description = 'Learning Path'

    name = fields.Char(string="Learning Path Name", required=True)
    course_id = fields.Many2one('slide.channel', string="Course", required=True)
    user_id = fields.Many2one('res.users', string="User")
    state = fields.Selection([
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ], default='not_started')

    section_ids = fields.One2many(
        'learning.path.section',
        'learning_path_id',
        string="Sections"
    )
