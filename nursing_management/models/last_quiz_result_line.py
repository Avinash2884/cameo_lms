from odoo import models, fields, api

class LastQuizResultLine(models.Model):
    _name = 'last.quiz.result.line'
    _description = 'Last Quiz Result Line'

    result_id = fields.Many2one(
        'last.quiz.result',
        string="Quiz Result",
        ondelete='cascade'
    )

    question_id = fields.Many2one(
        'slide.question',
        string='Question',
        required=True
    )

    attempts = fields.Integer(string='Attempts', default=0)

    marks = fields.Integer(string='Marks', compute='_compute_marks', store=True)

    @api.depends('attempts')
    def _compute_marks(self):
        for rec in self:
            if rec.attempts == 1:
                rec.marks = 10
            elif rec.attempts == 2:
                rec.marks = 7
            elif rec.attempts >= 3:
                rec.marks = 5
            else:
                rec.marks = 0
