from odoo import models, fields

class CourseAccessRequestWizard(models.TransientModel):
    _name = 'course.access.request.wizard'
    _description = 'Request Access Wizard'

    course_id = fields.Many2one(
        'slide.channel',
        string='Course',
        required=True
    )
    message = fields.Text(
        string='Message',
        default="I would like to request access to this course."
    )

    def send_request(self):
        pass
