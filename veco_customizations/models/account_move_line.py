# -*- coding: utf-8 -*-
# Copyright 2026 Morwi Encoders Consulting SA de CV
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import api, models


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    @api.model
    def _veco_strip_default_code(self, name, product):
        """Remove the product internal reference from a customer invoice line label.

        Odoo builds the label as "[CODE] Product name" plus the sales description.
        VECO does not want the code in the description (PDF and CFDI
        ``Descripcion``); it is already printed/sent apart (``NoIdentificacion``).

        - "[CODE]" at the start is removed.
        - The product name is removed too when it is the code itself
          (e.g. "[SERVICIOF] SERVICIOF\\nFiltro ..." -> "Filtro ...").
        - A product name different from the code is kept
          (e.g. "[Renta] Renta contadores Climet" -> "Renta contadores Climet").
        """
        code = product.default_code if product else False
        if not name or not code:
            return name
        text = name.strip()
        tag = "[%s]" % code
        if text.startswith(tag):
            text = text[len(tag):].lstrip()
        first, sep, rest = text.partition("\n")
        if first.strip() == code:
            text = rest
        elif product.name == code and first.startswith(code + " "):
            text = first[len(code):] + sep + rest
        text = text.strip()
        return text or product.name or name

    def _veco_lines_without_code(self):
        """Draft customer invoice product lines whose label still has the code."""
        return self.filtered(
            lambda line: line.display_type == "product"
            and line.product_id.default_code
            and line.name
            and line.move_id.state == "draft"
            and line.move_id.is_sale_document(include_receipts=True)
            and self._veco_strip_default_code(line.name, line.product_id) != line.name
        )

    def _veco_strip_code_from_name(self):
        for line in self._veco_lines_without_code():
            line.name = self._veco_strip_default_code(line.name, line.product_id)

    def _compute_name(self):
        super()._compute_name()
        self._veco_strip_code_from_name()

    @api.model_create_multi
    def create(self, vals_list):
        lines = super().create(vals_list)
        lines._veco_strip_code_from_name()
        return lines

    def write(self, vals):
        res = super().write(vals)
        if "name" in vals or "product_id" in vals:
            self._veco_strip_code_from_name()
        return res
