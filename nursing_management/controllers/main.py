# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request


class NursingDashboard(http.Controller):

    @http.route('/nursing/tiles/data', auth='user', type='json', csrf=False)
    def get_tiles_data(self):

        # Total nurses
        total_nurses = request.env['hr.employee'].search_count([
            ('job_id.name', 'ilike', 'nurse')
        ])

        # Total departments
        total_departments = request.env['hr.department'].search_count([])

        # Total courses
        total_courses = request.env['slide.channel'].search_count([])

        # All enrollments (ignore invited)
        enrollments = request.env['slide.channel.partner'].sudo().search([
            ('member_status', '!=', 'invited')
        ])

        completed_courses = enrollments.filtered(
            lambda r: r.member_status == 'completed'
        )

        pending_courses = enrollments.filtered(
            lambda r: r.member_status in ['joined', 'ongoing']
        )

        return {
            'total_nurses': total_nurses,
            'total_departments': total_departments,
            'total_courses': total_courses,
            'completed_courses': len(completed_courses),
            'pending_courses': len(pending_courses),
        }

    @http.route('/nursing/nurses/data', auth='user', type='json', csrf=False)
    def get_nurses_data(self):
        """Return nurse count per department"""
        data = []
        departments = request.env['hr.department'].search([])
        for dept in departments:
            nurse_count = request.env['hr.employee'].search_count([
                ('department_id', '=', dept.id),
                ('job_id.name', 'ilike', 'nurse')
            ])
            data.append({
                'department': dept.name,
                'nurses': nurse_count,
            })
        return data

    @http.route('/elearning/course_progress', type='json', auth='user', csrf=False)
    def course_progress(self):
        """Return course progress for logged-in user"""
        user = request.env.user
        data = []

        # Get all courses where user is enrolled
        courses = request.env['slide.channel'].sudo().search([
            ('partner_ids.user_id', '=', user.id)
        ])

        for course in courses:
            total_slides = course.slide_ids.filtered(lambda s: s.active)
            total_count = len(total_slides)

            # Count slides completed by this user
            completed_count = 0
            for slide in total_slides:
                completed_count += len(
                    slide.slide_partner_ids.filtered(lambda sp: sp.partner_id.user_id == user and sp.completed))

            progress = (completed_count / total_count * 100) if total_count else 0
            data.append({
                'name': course.name,
                'progress': round(progress, 2),
                'color': '#' + ('%06X' % (hash(course.name) & 0xFFFFFF))
            })
        return data

    @http.route('/nursing/course/nurse_chart', type='json', auth='user', csrf=False)
    def course_nurse_chart(self):

        data = []
        courses = request.env['slide.channel'].sudo().search([])

        for course in courses:
            count = request.env['slide.channel.partner'].sudo().search_count([
                ('channel_id', '=', course.id),
                ('member_status', 'in', ['joined', 'ongoing', 'completed']),
            ])

            if count:
                data.append({
                    'course': course.name,
                    'count': count,
                })

        return data
