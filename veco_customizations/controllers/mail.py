# Copyright 2026 Morwi Encoders Consulting SA de CV / License LGPL-3.0

from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.mail import MailController


class VecoMailController(MailController):

    @http.route()
    def mail_action_view(self, model=None, res_id=None, access_token=None, **kwargs):
        """Notification e-mails sent before the Odoo 19 migration link to
        ``hr.expense.sheet`` (expense reports), a model that no longer exists.
        The upgrade kept the old report id in ``hr.expense.former_sheet_id``,
        so send the user to the expense that came from that report instead of
        falling back to Discuss."""
        if model == 'hr.expense.sheet' and res_id:
            try:
                sheet_id = int(res_id)
            except (TypeError, ValueError):
                sheet_id = False
            expense = sheet_id and request.env['hr.expense'].sudo().search(
                [('former_sheet_id', '=', sheet_id)], order='id', limit=1)
            if expense:
                model, res_id = 'hr.expense', expense.id
        return super().mail_action_view(model=model, res_id=res_id, access_token=access_token, **kwargs)
