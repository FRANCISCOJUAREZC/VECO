# -*- coding: utf-8 -*-
# Copyright 2026 Morwi Encoders Consulting SA de CV
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).
"""Remove the product internal reference from draft customer invoice lines.

Posted invoices are left as they are: their label must match the stamped CFDI.
"""

import logging

from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    aml_model = env["account.move.line"]
    lines = aml_model.search([
        ("move_id.state", "=", "draft"),
        ("move_id.move_type", "in", ("out_invoice", "out_refund")),
        ("display_type", "=", "product"),
        ("product_id.default_code", "!=", False),
    ])
    count = 0
    for line in lines:
        name = aml_model._veco_strip_default_code(line.name, line.product_id)
        if name != line.name:
            # SQL: avoid recomputing the draft invoices for a label change
            cr.execute("UPDATE account_move_line SET name = %s WHERE id = %s", (name, line.id))
            count += 1
    aml_model.invalidate_model(["name"])
    _logger.info("veco_customizations 2.0.10: product code removed from %s draft invoice lines", count)
