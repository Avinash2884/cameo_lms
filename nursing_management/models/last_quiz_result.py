from odoo import models, fields


class LastQuizResult(models.Model):
    _name = 'last.quiz.result'
    _description = 'Last Quiz Result'
    _order = 'attempt_date desc'
    _rec_name = 'quiz_id'

    user_id = fields.Many2one(
        'res.users',
        string="User",
        required=True,
        ondelete='cascade'
    )

    partner_id = fields.Many2one(
        'res.partner',
        string="Partner",
        related='user_id.partner_id',
        store=True
    )

    course_id = fields.Many2one(
        'slide.channel',
        string="Course",
        required=True,
        ondelete='cascade'
    )

    quiz_id = fields.Many2one(
        'slide.slide',
        string="Quiz",
        required=True,
        ondelete='cascade'
    )

    quiz_attempt = fields.Integer(
        string="Quiz Attempt No",
        required=False
    )

    attempt_date = fields.Datetime(
        string="Attempt Date",
        default=fields.Datetime.now
    )

    total_questions = fields.Integer(
        string="Total Questions"
    )

    total_score = fields.Integer(
        string="Total Score"
    )

    score_percentage = fields.Float(
        string="Score (%)",
        digits=(5, 2)
    )
    line_ids = fields.One2many(
        'last.quiz.result.line',
        'result_id',
        string="Question Results"
    )
