# Copyright 2026 Morwi Encoders Consulting SA de CV
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import models


class AccountAgedPartnerBalanceReportHandler(models.AbstractModel):
    _inherit = 'account.aged.partner.balance.report.handler'

    def _aged_partner_report_custom_engine_common(self, options, internal_type, current_groupby, next_groupby, offset=0, limit=None):
        """Always fill due_date with the journal item maturity date.

        Standard fills it with the aging date, which is the invoice date when
        the report is aged by invoice date; the "Fecha límite" column must
        keep showing the due date.
        """
        rslt = super()._aged_partner_report_custom_engine_common(
            options, internal_type, current_groupby, next_groupby, offset=offset, limit=limit)
        if current_groupby != 'id' or not rslt:
            return rslt
        amls = self.env['account.move.line'].browse(
            [aml_id for aml_id, _values in rslt])
        due_dates = {aml.id: aml.date_maturity or aml.date for aml in amls}
        for aml_id, values in rslt:
            values['due_date'] = due_dates.get(aml_id)
        return rslt
