from odoo.addons.web.controllers.home import Home
from odoo.http import request

class LoginRedirect(Home):

    def _login_redirect(self, uid, redirect=None):
        user = request.env['res.users'].browse(uid)
        print("⚡ LoginRedirect: UID =", uid, "User =", user.name)

        # 🔹 Admin first
        if user.has_group('nursing_management.group_nursing_admin'):
            action = request.env.ref('nursing_management.action_nursing_admin_dashboard')
            redirect = f'/web#action={action.id}'
            print("➡ Admin Dashboard Redirect to action_id:", action.id)

        # 🔹 Nurse next
        elif user.has_group('nursing_management.group_nursing_nurse'):
            action = request.env.ref('nursing_management.action_nurse_dashboard')
            redirect = f'/web#action={action.id}'
            print("➡ Nurse Dashboard Redirect to action_id:", action.id)

        else:
            print("➡ Default redirect")

        return super()._login_redirect(uid, redirect=redirect)
