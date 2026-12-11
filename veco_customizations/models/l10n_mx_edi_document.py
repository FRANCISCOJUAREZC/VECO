# -*- coding: utf-8 -*-
# Copyright 2026 Morwi Encoders Consulting SA de CV
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import models


class L10nMxEdiDocument(models.Model):
    _inherit = "l10n_mx_edi.document"

    def _add_base_lines_cfdi_values(self, cfdi_values, base_lines, global_invoice=False):
        """CFDI ``Descripcion`` without the product internal reference.

        The code is already sent in ``NoIdentificacion``. This also covers labels
        typed by hand or invoices created before this change.
        """
        res = super()._add_base_lines_cfdi_values(cfdi_values, base_lines, global_invoice=global_invoice)
        if not global_invoice:
            aml_model = self.env["account.move.line"]
            for base_line in cfdi_values.get("base_lines") or base_lines:
                line_values = base_line.get("l10n_mx_cfdi_values") or {}
                if line_values.get("description"):
                    line_values["description"] = aml_model._veco_strip_default_code(
                        line_values["description"], base_line.get("product_id"))
        return res
