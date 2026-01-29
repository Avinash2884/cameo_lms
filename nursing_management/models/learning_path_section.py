from odoo import models, fields, api , _


class LearningPathSection(models.Model):
    _name = 'learning.path.section'
    _description = 'Learning Path Section'

    learning_path_id = fields.Many2one(
        'learning.path',
        ondelete='cascade'
    )

    section_id = fields.Many2one(
        'slide.slide',
        string="Section"
    )

    name = fields.Char(string="Section Name")

    state = fields.Selection([
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ], default='not_started')

    slide_ids = fields.Many2many('slide.slide', string="Slides")

