from datetime import datetime, time

import base_url

from odoo import http, fields, tools
from odoo.http import request


class NurseDashboard(http.Controller):

    @http.route('/nurse/dashboard/data', type='json', auth='user')
    def nurse_dashboard_data(self):

        user = request.env.user
        partner = user.partner_id
        employee = request.env['hr.employee'].sudo().search(
            [('user_id', '=', user.id)], limit=1
        )
        assigned_modules = request.env['assigned.modules'].sudo().search([
            ('user_id', '=', user.id)
        ])

        total_modules = len(assigned_modules)
        completed_modules = 0
        total_progress = 0
        course_progress = []

        for rec in assigned_modules:
            progress_rec = request.env['slide.channel.partner'].sudo().search([
                ('partner_id', '=', partner.id),
                ('channel_id', '=', rec.course_id.id)
            ], limit=1)

            completion = int(progress_rec.completion) if progress_rec else 0

            if completion == 100:
                completed_modules += 1

            total_progress += completion

            course_progress.append({
                'course': rec.course_id.name,
                'progress': completion,
            })

        overall_progress = int(total_progress / total_modules) if total_modules else 0

        last_course = request.env['slide.channel.partner'].sudo().search(
            [('partner_id', '=', partner.id), ('completion', '!=', 100)],
            order='write_date desc', limit=1
        )

        last_course_data = None

        if last_course:
            SlidePartner = request.env['slide.slide.partner'].sudo()

            # 1️⃣ Not completed slide (resume)
            last_slide_partner = SlidePartner.search([
                ('partner_id', '=', partner.id),
                ('slide_id.channel_id', '=', last_course.channel_id.id),
                ('completed', '=', False),
            ], order='write_date desc', limit=1)

            # 2️⃣ Fallback: last watched slide (if all completed)
            if not last_slide_partner:
                last_slide_partner = SlidePartner.search([
                    ('partner_id', '=', partner.id),
                    ('slide_id.channel_id', '=', last_course.channel_id.id),
                ], order='write_date desc', limit=1)

            last_course_data = {
                'course_id': last_course.channel_id.id,
                'course_name': last_course.channel_id.name,
                'slide_id': last_slide_partner.slide_id.id if last_slide_partner else False,
                'completed': last_slide_partner.completed if last_slide_partner else False,
            }

        print("Last course data:", last_course_data)

        today = datetime.today().date()

        shift = request.env['planning.slot'].sudo().search([
            ('user_id', '=', user.id),
            ('start_datetime', '>=', datetime.combine(today, datetime.min.time())),
            ('start_datetime', '<=', datetime.combine(today, datetime.max.time())),
        ], limit=1, order='start_datetime asc')

        shift_info = {}
        if shift:
            shift_info = {
                'id': shift.id,
                'start': fields.Datetime.context_timestamp(user, shift.start_datetime).strftime("%H:%M"),
                'end': fields.Datetime.context_timestamp(user, shift.end_datetime).strftime("%H:%M"),
                'department': shift.department_id.name if shift.department_id else '',
                'supervisor': shift.manager_id.name if shift.manager_id else '',
                'state': shift.state,
            }
            print("Today's Shift Info:", shift_info)  # 👈 print here
        else:
            shift_info = None
            print("No shift allocated today.")

        learning_paths = request.env['learning.path'].sudo().search([('user_id', '=', user.id)])
        learning_path_data = []
        for lp in learning_paths:
            sections = []
            for sec in lp.section_ids:
                slides = [{'slide_id': s.id, 'slide_name': s.name} for s in sec.slide_ids]
                sections.append({'section_id': sec.id, 'section_name': sec.name, 'slides': slides})
            learning_path_data.append(
                {'course_id': lp.course_id.id, 'course_name': lp.course_id.name, 'sections': sections})

        return {
            'name': employee.name if employee else user.name,
            'email': user.login,
            'total_modules': total_modules,
            'completed_modules': completed_modules,
            'progress': overall_progress,
            'courses': course_progress,
            'shifts': shift_info,
            'last_course': last_course_data,
            'learning_paths': learning_path_data
        }

    @http.route('/nurse/completed_courses', type='json', auth='user')
    def nurse_completed_courses(self):
        partner = request.env.user.partner_id

        records = request.env['slide.channel.partner'].sudo().search([
            ('partner_id', '=', partner.id),
            ('completion', '=', 100),
        ])

        return [{
            'course_id': rec.channel_id.id,
            'course_name': rec.channel_id.name,
        } for rec in records]

    # @http.route('/nurse/last_course', type='json', auth='user')
    # def nurse_last_course(self):
    #     partner = request.env.user.partner_id
    #     user = request.env.user
    #     print("Current User:", user.name, "Partner ID:", partner.id)
    #
    #     # Get last unfinished course ordered by most recently accessed
    #     last_course = request.env['slide.channel.partner'].sudo().search(
    #         [('partner_id', '=', partner.id), ('completion', '!=', 100)],
    #         order='write_date desc', limit=1
    #     )
    #     print("Last unfinished course record:", last_course)
    #
    #     if last_course:
    #         # Find last unfinished slide in that course
    #         last_slide = request.env['slide.slide.partner'].sudo().search(
    #             [('partner_id', '=', partner.id),
    #              ('slide_id.channel_id', '=', last_course.channel_id.id),
    #              ('state', '!=', 'done')],
    #             order='id asc', limit=1
    #         )
    #         print("Last unfinished slide record:", last_slide)
    #
    #         result = {
    #             'course_id': last_course.channel_id.id,
    #             'course_name': last_course.channel_id.name,
    #             'slide_id': last_slide.slide_id.id if last_slide else False,
    #         }
    #         print("Returning last course info:", result)
    #         return result
    #
    #     print("No unfinished courses found")
    #     return {}

    # @http.route('/nurse/last_course', type='json', auth='user')
    # def nurse_last_course(self):
    #     print("jai")
    #     user = request.env.user
    #     partner = user.partner_id
    #
    #     print("Current User:", user.name, "Partner ID:", partner.id)
    #
    #     # 1️⃣ Get courses assigned to this user
    #     assigned_courses = request.env['assigned.modules'].sudo().search([
    #         ('user_id', '=', user.id)
    #     ])
    #
    #     course_ids = assigned_courses.mapped('course_id').ids
    #     print("Assigned Course IDs:", course_ids)
    #
    #     if not course_ids:
    #         print("No assigned courses")
    #         return {}
    #
    #     # 2️⃣ Get last unfinished assigned course (slide progress table)
    #     last_course = request.env['slide.channel.partner'].sudo().search(
    #         [
    #             ('partner_id', '=', partner.id),
    #             ('channel_id', 'in', course_ids),
    #             ('completion', '!=', 100)
    #         ],
    #         order='write_date desc',
    #         limit=1
    #     )
    #
    #     print("Last unfinished assigned course:", last_course)
    #
    #     if not last_course:
    #         print("No unfinished assigned courses found")
    #         return {}
    #
    #     # 3️⃣ Get last unfinished QUIZ slide in that course
    #     last_quiz_slide = request.env['slide.slide.partner'].sudo().search(
    #         [
    #             ('partner_id', '=', partner.id),
    #             ('slide_id.channel_id', '=', last_course.channel_id.id),
    #             ('slide_id.is_quiz', '=', True),  # 🔥 QUIZ only
    #             ('state', '!=', 'done')
    #         ],
    #         order='id asc',
    #         limit=1
    #     )
    #
    #     print("Last unfinished quiz slide:", last_quiz_slide)
    #
    #     result = {
    #         'course_id': last_course.channel_id.id,
    #         'course_name': last_course.channel_id.name,
    #         'quiz_id': last_quiz_slide.slide_id.id if last_quiz_slide else False,
    #         'quiz_name': last_quiz_slide.slide_id.name if last_quiz_slide else False,
    #     }
    #
    #     print("Returning last quiz info:", result)
    #     return result

    @http.route('/elearning/course/basic', type='json', auth='user')
    def get_course_title_author(self):
        courses = request.env['slide.channel'].sudo().search([])
        result = []
        for course in courses:
            result.append({
                'course_id': course.id,
                'course_title': course.name,
                'module_author': course.module_author or '',
                'image_url': f"/web/image/slide.channel/{course.id}/image_1920"
            })

        print(result, "result")

        return {
            'status': True,
            'courses': result
        }

    @http.route('/elearning/course/with_contents', type='json', auth='user')
    def get_course_with_contents(self, courseId=None):

        if not courseId:
            return {
                'status': False,
                'message': 'courseId is required'
            }

        # Fetch only the given course
        course = request.env['slide.channel'].sudo().browse(int(courseId))

        if not course.exists():
            return {
                'status': False,
                'message': 'Course not found'
            }

        slides = request.env['slide.slide'].sudo().search([
            ('channel_id', '=', course.id),
            ('is_published', '=', True),
            ('slide_category', '!=', 'section')
        ], order='sequence asc')

        base_url = request.env['ir.config_parameter'].sudo().get_param('web.base.url')

        contents = []
        for slide in slides:
            contents.append({
                'content_id': slide.id,
                'title': slide.name,
                'type': slide.slide_category,  # video / quiz / document
                'duration': slide.completion_time or '00:00',
                'video_url': slide.url if slide.slide_category else None,
                # document (DIRECT from field)
                'document_url': (
                    f"{base_url}/web/content/slide.slide/{slide.id}/document_binary_content?download=true"
                    if slide.slide_category == 'document' else None
                ),
                'document_name': slide.name if slide.slide_category == 'document' else None,

            })

        result = {
            'course_id': course.id,
            'course_name': course.name,
            'module_author': course.module_author or '',
            'contents': contents
        }

        print("✅ FINAL RESULT:", result)

        return {
            'status': True,
            'data': result
        }

    @http.route('/last_quiz_results', type='json', auth='user')
    def get_last_quiz_results(self):
        user = request.env.user
        print("🔹 Logged-in User:", user.name)

        if not user:
            print("❌ User not found")
            return {'status': False, 'message': 'User not found'}

        results = request.env['last.quiz.result'].sudo().search([
            ('user_id', '=', user.id)
        ], order='attempt_date desc')

        print(f"🔹 Total Quiz Results Found: {len(results)}")

        data = []
        for res in results:
            # ensure marks are computed and stored
            res.line_ids._compute_marks()

            print("====================================")
            print(f"Quiz: {res.quiz_id.name}")
            print(f"Course: {res.course_id.name}")
            print(f"Attempt #: {res.quiz_attempt}")
            print(f"Total Questions: {res.total_questions}")
            print(f"Total Score: {res.total_score}")
            print(f"Score Percentage: {res.score_percentage}")
            print(f"Attempt Date: {res.attempt_date}")

            lines = []
            for line in res.line_ids:
                print(f"➤ Question: {line.question_id.question}, Attempts: {line.attempts}, Marks: {line.marks}")
                lines.append({
                    'question': line.question_id.question,
                    'attempts': line.attempts,
                    'marks': line.marks,
                })

            data.append({
                'quiz': res.quiz_id.name,
                'course': res.course_id.name,
                'quiz_attempt': res.quiz_attempt,
                'total_questions': res.total_questions,
                'total_score': res.total_score,
                'score_percentage': res.score_percentage,
                'lines': lines,
                'attempt_date': res.attempt_date,
            })

        print("🔹 API Response Prepared")
        return {'status': True, 'results': data}

    @http.route('/api/course/full/contents', type='json', auth='user')
    def course_full_contents(self, course_id=None):

        if not course_id:
            return {'status': False, 'message': 'course_id is required'}

        try:
            course_id = int(course_id)
        except:
            return {'status': False, 'message': 'Invalid course_id'}

        course = request.env['slide.channel'].sudo().browse(course_id)
        if not course.exists():
            return {'status': False, 'message': 'Course not found'}

        base_url = request.env['ir.config_parameter'].sudo().get_param('web.base.url')

        slides = request.env['slide.slide'].sudo().search([
            ('channel_id', '=', course.id),
            ('is_published', '=', True)
        ], order='sequence asc')

        contents = []

        for slide in slides:

            if slide.slide_category == 'section':
                contents.append({
                    'slide_id': slide.id,
                    'title': slide.name,
                    'type': 'section',
                    'sequence': slide.sequence
                })
                continue

            data = {
                'slide_id': slide.id,
                'title': slide.name,
                'type': slide.slide_category,
                'duration': slide.completion_time or 0,
                'published_date': slide.date_published or False,
                'total_views': slide.total_views or 0
            }

            # 🎥 VIDEO
            if slide.slide_category == 'video':
                data.update({
                    'video_url': slide.url or slide.video_url or '',
                    'allow_preview': slide.is_preview
                })

            # 📄 DOCUMENT (FIXED)
            elif slide.slide_category == 'document':
                data.update({
                    'document_url': f"{base_url}/web/content/slide.slide/{slide.id}/document_binary_content?download=true",
                    'document_name': slide.name
                })

            # 📝 QUIZ
            elif slide.slide_category == 'quiz':
                questions = []
                for q in slide.question_ids:
                    questions.append({
                        'question_id': q.id,
                        'question': q.question,
                        'answers': [{
                            'answer_id': a.id,
                            'answer': a.text_value
                        } for a in q.answer_ids]
                    })

                data.update({
                    'questions': questions,
                    'points': {
                        'first_try': slide.quiz_first_attempt_reward or 0,
                        'second_try': slide.quiz_second_attempt_reward or 0,
                        'third_try': slide.quiz_third_attempt_reward or 0
                    }
                })

            # 🎓 CERTIFICATION
            elif slide.slide_category == 'certification':
                data.update({
                    'certificate': {
                        'id': slide.survey_id.id if slide.survey_id else False,
                        'name': slide.survey_id.title if slide.survey_id else '',
                        'passing_score': slide.survey_id.scoring_success_min if slide.survey_id else 0,
                        'attempts_limit': slide.survey_id.attempts_limit if slide.survey_id else 0
                    }
                })

            contents.append(data)

        return {
            'status': True,
            'course': {
                'id': course.id,
                'name': course.name,
                'module_author': course.module_author or '',
                'contents': contents
            }
        }

    # Mark as completed
    @http.route('/api/lesson/complete', type='json', auth='user')
    def mark_lesson_complete(self, slide_id=None):
        user = request.env.user

        if not slide_id:
            return {'status': False, 'message': 'slide_id missing'}

        rec = request.env['slide.slide.partner'].sudo().search([
            ('slide_id', '=', slide_id),
            ('partner_id', '=', user.partner_id.id)
        ], limit=1)

        if rec:
            rec.completed = True
        else:
            request.env['slide.slide.partner'].sudo().create({
                'slide_id': slide_id,
                'partner_id': user.partner_id.id,
                'completed': True,
            })

        return {'status': True}

    # 14-01-2026

    # quiz questions with option api (In this api you can get Course id, slide id, course name, questions, option id, options, answers, title of quiz, total question in that quiz)
    @http.route('/api/course/quiz/questions', type='json', auth='user')
    def quiz_questions_with_options(self, course_id=None, slide_id=None):

        if not course_id or not slide_id:
            return {
                'status': False,
                'message': 'course_id and slide_id are required'
            }

        try:
            course_id = int(course_id)
            slide_id = int(slide_id)
        except:
            return {
                'status': False,
                'message': 'Invalid course_id or slide_id'
            }

        # Validate Course
        course = request.env['slide.channel'].sudo().browse(course_id)
        if not course.exists():
            return {'status': False, 'message': 'Course not found'}

        # Validate Quiz Slide
        slide = request.env['slide.slide'].sudo().browse(slide_id)
        if not slide.exists():
            return {'status': False, 'message': 'Quiz slide not found'}

        if slide.channel_id.id != course.id:
            return {
                'status': False,
                'message': 'Quiz does not belong to this course'
            }

        if slide.slide_category != 'quiz':
            return {
                'status': False,
                'message': 'Provided slide_id is not a quiz'
            }

        questions = []

        for q in slide.question_ids:
            questions.append({
                'question_id': q.id,
                'question': q.question,
                'options': [
                    {
                        'option_id': a.id,
                        'option': a.text_value,
                        'is_correct': a.is_correct
                    }
                    for a in q.answer_ids
                ]
            })

        return {
            'status': True,
            'course': {
                'id': course.id,
                'name': course.name
            },
            'quiz': {
                'slide_id': slide.id,
                'title': slide.name,
                'total_questions': len(questions),
                'questions': questions
            }
        }

    # quiz questions with answers(course id, slide id, course name, correct answer id , options, questions, slide id, title, total questions)
    @http.route('/api/course/quiz/questions/with-answer', type='json', auth='user')
    def quiz_questions_with_correct_answer(self, course_id=None, slide_id=None):

        if not course_id or not slide_id:
            return {
                'status': False,
                'message': 'course_id and slide_id are required'
            }

        try:
            course_id = int(course_id)
            slide_id = int(slide_id)
        except:
            return {
                'status': False,
                'message': 'Invalid course_id or slide_id'
            }

        # Validate Course
        course = request.env['slide.channel'].sudo().browse(course_id)
        if not course.exists():
            return {'status': False, 'message': 'Course not found'}

        # Validate Quiz Slide
        slide = request.env['slide.slide'].sudo().browse(slide_id)
        if not slide.exists():
            return {'status': False, 'message': 'Quiz slide not found'}

        if slide.channel_id.id != course.id:
            return {
                'status': False,
                'message': 'Quiz does not belong to this course'
            }

        if slide.slide_category != 'quiz':
            return {
                'status': False,
                'message': 'Provided slide_id is not a quiz'
            }

        questions = []

        for q in slide.question_ids:
            correct_answers = [
                a.id for a in q.answer_ids if a.is_correct
            ]

            questions.append({
                'question_id': q.id,
                'question': q.question,
                'options': [
                    {
                        'option_id': a.id,
                        'option': a.text_value
                    }
                    for a in q.answer_ids
                ],
                'correct_answer_ids': correct_answers
            })

        return {
            'status': True,
            'course': {
                'id': course.id,
                'name': course.name
            },
            'quiz': {
                'slide_id': slide.id,
                'title': slide.name,
                'total_questions': len(questions),
                'questions': questions
            }
        }

    # course id with enrolled status, message for join this course
    @http.route('/api/course/join', type='json', auth='user', methods=['POST'])
    def join_course(self, course_id=None):

        if not course_id:
            return {'status': False, 'message': 'course_id is required'}

        course = request.env['slide.channel'].sudo().browse(int(course_id))
        if not course.exists():
            return {'status': False, 'message': 'Course not found'}

        partner = request.env.user.partner_id

        # Already joined
        if partner in course.partner_ids:
            return {
                'status': True,
                'enrolled': True,
                'message': 'Already enrolled'
            }

        # 🔥 REAL ODOO JOIN
        course._action_add_members(partner)

        return {
            'status': True,
            'enrolled': True,
            'message': 'Course joined successfully',
            'course_id': course.id
        }

    # Learning objective api
    @http.route('/api/course/learning_objectives', type='json', auth='user', methods=['POST'])
    def get_learning_objectives(self, course_id=None):

        if not course_id:
            return {'status': False, 'message': 'course_id is required'}

        try:
            course_id = int(course_id)
        except:
            return {'status': False, 'message': 'Invalid course_id'}

        course = request.env['slide.channel'].sudo().browse(course_id)
        if not course.exists():
            return {'status': False, 'message': 'Course not found'}

        # 🔹 HTML → Plain text (SAFE)
        plain_text = tools.html2plaintext(course.learning_objectives or "")

        return {
            'status': True,
            'course_id': course.id,
            'learning_objectives': plain_text.strip()
        }

    # course name, course id, duration, accredited by, module author api
    @http.route('/api/course/details', type='json', auth='user', methods=['POST'])
    def get_course_details(self, course_id=None):
        if not course_id:
            return {'status': False, 'message': 'course_id is required'}

        try:
            course_id = int(course_id)
        except ValueError:
            return {'status': False, 'message': 'Invalid course_id'}

        # Fetch the course
        course = request.env['slide.channel'].sudo().browse(course_id)
        if not course.exists():
            return {'status': False, 'message': 'Course not found'}

        return {
            'status': True,
            'data': {
                'course_id': course.id,
                'course_name': course.name,
                'accredited_by': course.accredited_by,
                'total_duration': course.total_duration,
                'module_author': course.module_author,
                'who_should_take': course.who_should_take,
            }
        }

    # Learning path based on the department in elearning
    @http.route('/api/user/learning_paths', type='json', auth='user', methods=['POST', 'GET'])
    def get_user_learning_paths(self):
        user = request.env.user
        employee = request.env['hr.employee'].sudo().search([('user_id', '=', user.id)], limit=1)

        # Fetch learning paths
        learning_paths = request.env['learning.path'].sudo().search([('user_id', '=', user.id)])
        learning_path_data = []
        for lp in learning_paths:
            sections = []
            for sec in lp.section_ids:
                slides = [{'slide_id': s.id, 'slide_name': s.name} for s in sec.slide_ids]
                sections.append({'section_id': sec.id, 'section_name': sec.name, 'slides': slides})
            learning_path_data.append(
                {'course_id': lp.course_id.id, 'course_name': lp.course_id.name, 'sections': sections})

        # You can also add other info like total_modules, completed_modules if needed
        return {
            'status': True,
            'data': {
                'name': employee.name if employee else user.name,
                'email': user.login,
                'learning_paths': learning_path_data,
            }
        }

    @http.route('/nurse/resume/courses', type='json', auth='user')
    def nurse_resume_courses(self):
        user = request.env.user
        partner = user.partner_id

        course_map = {}

        slide_partners = request.env['slide.slide.partner'].sudo().search([
            ('partner_id', '=', partner.id),
            ('slide_id.channel_id', '!=', False)
        ])

        for rec in slide_partners:
            course = rec.slide_id.channel_id

            if course.id not in course_map:
                course_map[course.id] = {
                    'course_name': course.name,
                    'total': len(course.slide_ids.filtered(lambda s: s.is_published)),
                    'completed': 0
                }

            if rec.completed:
                course_map[course.id]['completed'] += 1

        resume_courses = []

        for data in course_map.values():
            if data['total'] == 0:
                continue

            progress = int((data['completed'] / data['total']) * 100)

            # ✅ only in-progress
            if 0 < progress < 100:
                resume_courses.append({
                    'course_name': data['course_name'],
                    'progress': progress
                })

        return {
            'status': True,
            'resume_courses': resume_courses
        }