from odoo import models


class SlideSlidePartner(models.Model):
    _inherit = 'slide.slide.partner'

    # def write(self, vals):
    #     print("🔹 slide.slide.partner WRITE called")
    #     print("Incoming vals:", vals)
    #
    #     # store old completed state
    #     before_completed = {rec.id: rec.completed for rec in self}
    #
    #     res = super(SlideSlidePartner, self).write(vals)
    #
    #     # trigger only when quiz is completed
    #     if vals.get('completed'):
    #         for rec in self:
    #             if before_completed.get(rec.id):
    #                 continue  # already completed before
    #
    #             print("✅ Quiz just completed")
    #
    #             partner = rec.partner_id
    #             quiz = rec.slide_id
    #             course = rec.channel_id
    #
    #             print("User:", partner.name)
    #             print("Course:", course.name)
    #             print("Quiz:", quiz.name)
    #
    #             # find user
    #             user = self.env['res.users'].search([
    #                 ('partner_id', '=', partner.id)
    #             ], limit=1)
    #
    #             if not user:
    #                 print("❌ No user found")
    #                 continue
    #
    #             # get or create last quiz result
    #             result = self.env['last.quiz.result'].search([
    #                 ('user_id', '=', user.id),
    #                 ('quiz_id', '=', quiz.id),
    #             ], limit=1)
    #
    #             if not result:
    #                 result = self.env['last.quiz.result'].create({
    #                     'user_id': user.id,
    #                     'course_id': course.id,
    #                     'quiz_id': quiz.id,
    #                 })
    #                 print("🎉 Last Quiz Result CREATED:", result.id)
    #             else:
    #                 print("⚠️ Using existing Last Quiz Result:", result.id)
    #
    #             # get quiz questions (CORRECT FIELD)
    #             questions = quiz.question_ids
    #             print("Total Questions:", len(questions))
    #
    #             for q in questions:
    #                 # attempts count
    #                 slide_partner = self.env['slide.slide.partner'].search([
    #                     ('partner_id', '=', partner.id),
    #                     ('slide_id', '=', quiz.id),
    #                 ], limit=1)
    #
    #                 attempts = slide_partner.quiz_attempts_count if slide_partner else 0
    #
    #                 print(f"➤ Question: {q.question} | Attempts: {attempts}")
    #
    #                 # avoid duplicate lines
    #                 line = self.env['last.quiz.result.line'].search([
    #                     ('result_id', '=', result.id),
    #                     ('question_id', '=', q.id),
    #                 ], limit=1)
    #
    #                 if not line:
    #                     self.env['last.quiz.result.line'].create({
    #                         'result_id': result.id,
    #                         'question_id': q.id,
    #                         'attempts': attempts,
    #                     })
    #
    #     return res

    def write(self, vals):
        before_completed = {rec.id: rec.completed for rec in self}
        res = super().write(vals)

        if vals.get('completed'):
            for rec in self:
                if before_completed.get(rec.id):
                    continue

                partner = rec.partner_id
                quiz = rec.slide_id
                course = rec.channel_id

                print("✅ Quiz Completed Triggered")
                print("User:", partner.name)
                print("Course:", course.name)
                print("Quiz:", quiz.name)

                user = self.env['res.users'].search([
                    ('partner_id', '=', partner.id)
                ], limit=1)
                if not user:
                    print("❌ No user found for partner")
                    continue

                # quiz attempt for this partner record
                quiz_attempt = rec.quiz_attempts_count or 1
                questions = quiz.question_ids
                total_questions = len(questions)
                total_score = 0

                print(f"Quiz Attempt #: {quiz_attempt}")
                print(f"Total Questions: {total_questions}")

                # get or create last quiz result
                result = self.env['last.quiz.result'].search([
                    ('user_id', '=', user.id),
                    ('quiz_id', '=', quiz.id),
                ], limit=1)

                if not result:
                    result = self.env['last.quiz.result'].create({
                        'user_id': user.id,
                        'course_id': course.id,
                        'quiz_id': quiz.id,
                        'quiz_attempt': quiz_attempt,
                        'total_questions': total_questions,
                        'total_score': 0,  # initially 0
                    })
                    print("🎉 Last Quiz Result CREATED:", result.id)
                else:
                    print("⚠️ Using existing Last Quiz Result:", result.id)

                for question in questions:
                    # determine marks per attempt
                    if quiz_attempt == 1:
                        marks = 10
                    elif quiz_attempt == 2:
                        marks = 7
                    else:
                        marks = 5

                    total_score += marks

                    print(f"➤ Question: {question.question}, Attempt: {quiz_attempt}, Marks: {marks}")

                    line = self.env['last.quiz.result.line'].search([
                        ('result_id', '=', result.id),
                        ('question_id', '=', question.id),
                    ], limit=1)

                    if not line:
                        self.env['last.quiz.result.line'].create({
                            'result_id': result.id,
                            'question_id': question.id,
                            'attempts': quiz_attempt,
                        })
                        print("   ✅ Line Created for Question:", question.question)
                    else:
                        print("   ⚠️ Line already exists for Question:", question.question)

                # calculate final score percentage
                max_score = total_questions * 10
                score_percentage = (total_score / max_score) * 100 if max_score else 0

                print("Total Score:", total_score)
                print("Score Percentage:", score_percentage)

                # 🔹 Update both total_score and score_percentage
                result.write({
                    'total_score': total_score,
                    'score_percentage': score_percentage,
                })

        return res
