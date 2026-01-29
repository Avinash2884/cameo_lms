from odoo import models, api

class SlideSlide(models.Model):
    _inherit = 'slide.slide'

    # @api.model
    # def create(self, vals):
    #     record = super().create(vals)
    #
    #     user = record.user_id
    #     partner = user.partner_id
    #     course = record.course_id
    #
    #     print("🟢 Course Assigned")
    #     print("User:", user.name)
    #     print("Course:", course.name)
    #
    #     # 1️⃣ Get all QUIZ slides in this course
    #     quiz_slides = self.env['slide.slide'].search([
    #         ('channel_id', '=', course.id),
    #         ('slide_category', '=', 'quiz')
    #     ])
    #
    #     for quiz in quiz_slides:
    #         # 2️⃣ Avoid duplicate records
    #         existing = self.env['last.quiz.result'].search([
    #             ('quiz_id', '=', quiz.id),
    #             ('student_id', '=', partner.id)
    #         ], limit=1)
    #
    #         if existing:
    #             continue
    #
    #         # 3️⃣ Create Last Quiz Result entry
    #         self.env['last.quiz.result'].create({
    #             'name': quiz.name,
    #             'course_id': course.id,
    #             'quiz_id': quiz.id,
    #             'student_id': partner.id,
    #             'quiz_score': 0.0,
    #             'attempted_count': 0,
    #             'completed': False,
    #             'attempt_date': False,
    #         })
    #
    #         print(f"✅ Quiz added for user: {quiz.name}")
    #
    #     return record