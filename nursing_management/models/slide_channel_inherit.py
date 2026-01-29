from odoo import models, fields, api , _

class NursingCourse(models.Model):
    _inherit = 'slide.channel'

    department_ids = fields.Many2many(
        'hr.department',
        string="Applicable Departments"
    )

    department_users_display = fields.Char(
        string="Department Users",
        compute="_compute_department_users_display"
    )
    module_author = fields.Char(string="Module Author")
    learning_objectives = fields.Html(string="Learning Objectives")
    who_should_take = fields.Char(
        string="Who should take the course",
    )
    accredited_by = fields.Char(
        string="Accredited by",
    )
    total_duration = fields.Float(string="Total Duration", compute='_compute_total_duration')

    @api.depends('slide_ids.completion_time')
    def _compute_total_duration(self):
        for channel in self:
            # Print channel info
            print(f"Computing total_duration for channel: {channel.name} (ID: {channel.id})")

            total = 0
            for slide in channel.slide_ids:
                print(f"  Slide: {slide.name}, completion_time: {slide.completion_time}")
                total += slide.completion_time

            channel.total_duration = total
            print(f"Total Duration set to: {channel.total_duration}")

    @api.depends('department_ids')
    def _compute_department_users_display(self):
        for rec in self:
            employees = self.env['hr.employee'].search([
                ('department_id', 'in', rec.department_ids.ids),
                ('user_id', '!=', False)
            ])
            rec.department_users_display = ", ".join(
                employees.mapped('user_id.name')
            )

    @api.model_create_multi
    def create(self, vals_list):
        courses = super(NursingCourse, self).create(vals_list)

        for course in courses:
            if hasattr(course, '_auto_assign_users'):
                course._auto_assign_users()

        return courses

    def write(self, vals):
        res = super().write(vals)
        self._auto_assign_users()
        return res

    def _auto_assign_users(self):
        Assigned = self.env['assigned.modules']
        Users = self.env['res.users']

        for course in self:
            users = Users.search([('active', '=', True)])

            for user in users:
                exists = Assigned.search([
                    ('course_id', '=', course.id),
                    ('user_id', '=', user.id),
                ], limit=1)

                if exists:
                    continue

                Assigned.create({
                    'course_id': course.id,
                    'user_id': user.id,
                })

    # def action_assign_course_to_users(self):
    #     AssignedModules = self.env['assigned.modules']
    #
    #     for course in self:
    #         if not course.department_ids:
    #             continue
    #
    #         # Selected departments-la irukkura employees
    #         employees = self.env['hr.employee'].search([
    #             ('department_id', 'in', course.department_ids.ids),
    #             ('user_id', '!=', False)
    #         ])
    #         print(employees,"Employees")
    #
    #         for emp in employees:
    #             # Already assigned irundhaa skip pannum
    #             existing = AssignedModules.search([
    #                 ('course_id', '=', course.id),
    #                 ('user_id', '=', emp.user_id.id),
    #             ], limit=1)
    #
    #             if existing:
    #                 continue
    #
    #             AssignedModules.create({
    #                 'course_id': course.id,
    #                 'department_id': emp.department_id.id,
    #                 'user_id': emp.user_id.id,
    #                 'state': 'assigned',
    #             })

    def action_assign_mandatory_course(self):
        Mandatory = self.env['mandatory.course.assignment']

        for course in self:
            if not course.department_ids:
                continue

            employees = self.env['hr.employee'].search([
                ('department_id', 'in', course.department_ids.ids),
                ('user_id', '!=', False)
            ])

            for emp in employees:
                existing = Mandatory.search([
                    ('course_id', '=', course.id),
                    ('user_id', '=', emp.user_id.id),
                ], limit=1)

                if existing:
                    continue

                Mandatory.create({
                    'course_id': course.id,
                    'department_id': emp.department_id.id,
                    'user_id': emp.user_id.id,
                    'state': 'assigned',
                })

    def action_assign_learning_path(self):
        LearningPath = self.env['learning.path']
        LearningPathSection = self.env['learning.path.section']

        for course in self:
            # Get employees in the selected departments with a user linked
            employees = self.env['hr.employee'].search([
                ('department_id', 'in', course.department_ids.ids),
                ('user_id', '!=', False)
            ])

            for emp in employees:
                # Skip if learning path already exists for this employee and course
                lp = LearningPath.search([
                    ('course_id', '=', course.id),
                    ('user_id', '=', emp.user_id.id)
                ], limit=1)
                if lp:
                    continue

                # 1️⃣ CREATE LEARNING PATH for this employee and course
                lp = LearningPath.create({
                    'name': course.name,
                    'course_id': course.id,
                    'user_id': emp.user_id.id,
                    'state': 'not_started'
                })

                # 2️⃣ FETCH ALL SLIDES IN THIS COURSE
                slides = self.env['slide.slide'].search([
                    ('channel_id', '=', course.id)
                ], order='sequence')

                # 3️⃣ CREATE A SECTION PER SLIDE
                for slide in slides:
                    # Skip if section already exists for this learning path and slide
                    existing_section = LearningPathSection.search([
                        ('learning_path_id', '=', lp.id),
                        ('name', '=', slide.name)
                    ], limit=1)
                    if existing_section:
                        continue

                    LearningPathSection.create({
                        'name': slide.name,  # section name = slide name
                        'learning_path_id': lp.id,
                        'slide_ids': [(6, 0, [slide.id])]  # assign the slide
                    })
