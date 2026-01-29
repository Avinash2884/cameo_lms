from odoo import models, api

class ResUsers(models.Model):
    _inherit = 'res.users'

    @api.model
    def _get_login_redirect_action(self):
        """Odoo 19: Decide dashboard based on user group"""
        user = self.env.user

        # Nurse → Nurse Dashboard
        if user.has_group('nursing_management.group_nurse_user'):
            return self.env.ref(
                'nursing_management.action_nurse_dashboard'
            ).id

        # Admin → Admin Dashboard
        if user.has_group('base.group_system'):
            return self.env.ref(
                'nursing_management.action_admin_dashboard'
            ).id

        return False
