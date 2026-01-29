from odoo import models, fields, api, _
from odoo.exceptions import AccessError


class AssignedModules(models.Model):
    _name = 'assigned.modules'
    _description = 'Assigned Modules'

    course_id = fields.Many2one(
        'slide.channel', string="Course", required=True,ondelete = 'cascade'
    )
    user_id = fields.Many2one(
        'res.users', string="User", required=True
    )


    can_access = fields.Boolean(
        compute="_compute_can_access",
        store=False
    )

    def _compute_can_access(self):
        Employee = self.env['hr.employee']

        for rec in self:
            employee = Employee.search([
                ('user_id', '=', rec.user_id.id)
            ], limit=1)

            # ✅ FINAL ACCESS RULE
            rec.can_access = bool(
                employee
                and rec.course_id.department_ids
                and employee.department_id in rec.course_id.department_ids
            )

    def action_view_course_website(self):
        self.ensure_one()

        if not self.can_access:
            raise AccessError("You are not allowed to access this course")

        return {
            'type': 'ir.actions.act_url',
            'url': self.course_id.website_url,
            'target': 'new',
        }

    def action_request_access(self):
        self.ensure_one()
        print("hai from request_access")
        return {
            'name': _('Request Access'),
            'type': 'ir.actions.act_window',
            'res_model': 'course.access.request.wizard',
            'view_mode': 'form',
            'target': 'new',   # 🔥 THIS IS REQUIRED FOR POPUP
            'context': {
                'default_course_id': self.course_id.id
            }
        }