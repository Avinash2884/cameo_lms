from odoo import models, api

class SlideAnswer(models.Model):
    _inherit = 'slide.answer'

    @api.model
    def create(self, vals):
        if isinstance(vals, list):
            answers = super().create(vals)
        else:
            answers = super().create([vals])

        for answer in answers:
            user = answer.create_uid              # ✅ FIXED
            question = answer.question_id

            if question and question.slide_id and question.slide_id.channel_id:
                quiz = question.slide_id
                course = quiz.channel_id

                existing = self.env['last.quiz.result'].search([
                    ('user_id', '=', user.id),
                    ('quiz_id', '=', quiz.id)
                ], limit=1)

                if not existing:
                    self.env['last.quiz.result'].create({
                        'user_id': user.id,
                        'quiz_id': quiz.id,
                        'course_id': course.id,
                    })

        return answers if isinstance(vals, list) else answers[0]
