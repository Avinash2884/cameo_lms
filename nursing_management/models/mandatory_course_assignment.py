from odoo import models, fields

class MandatoryCourseAssignment(models.Model):
    _name = 'mandatory.course.assignment'
    _description = 'Mandatory Course Assignment'

    course_id = fields.Many2one('slide.channel', string="Course")
    department_id = fields.Many2one('hr.department', string="Department")
    user_id = fields.Many2one('res.users', string="User")
    state = fields.Selection([('draft', 'Draft'), ('assigned', 'Assigned')], default='draft')

    # def action_view_course_website(self):
    #     self.ensure_one()
    #     if not self.course_id.website_url:
    #         return False
    #     return {
    #         'type': 'ir.actions.act_url',
    #         'url': self.course_id.website_url,
    #         'target': 'new',
    #     }

    def action_view_course_website(self):
        self.ensure_one()

        course = self.course_id.sudo()  # 🔥 record rule bypass

        if not course.website_url:
            return False

        return {
            'type': 'ir.actions.act_url',
            'url': course.website_url,
            'target': 'new',
        }


