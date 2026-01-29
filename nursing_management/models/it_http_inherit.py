from odoo import models
from odoo.http import request

class IrHttp(models.AbstractModel):
    _inherit = "ir.http"

    @classmethod
    def _post_login(cls, uid):
        res = super()._post_login(uid)

        user = request.env["res.users"].sudo().browse(uid)

        if not user.onboarding_completed:
            request.session["force_onboarding"] = True

        return res
