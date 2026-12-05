# -*- coding: utf-8 -*-
# Copyright 2026 Morwi Encoders Consulting SA de CV
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).
""""Factura Exportación" with the same layout as "Factura Nacional Veco".

The report (``account.report_invoice_with_payments_copy_6``) is a Studio
copy that rendered an old Studio document. Its main template is rewritten to
render the standard invoice (``account.report_invoice``, the same path as
"Factura Nacional Veco", customized in report/account_move_templates.xml)
with ``veco_export`` set, which adds the customer NIT. The old Studio
document is left untouched, only no longer called.
"""

import json
import logging

from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)

EXPORT_REPORT = "account.report_invoice_with_payments_copy_6"
NATIONAL_REPORT = "account.report_invoice_with_payments"


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    view = env["ir.ui.view"].with_context(active_test=False).search(
        [("key", "=", EXPORT_REPORT), ("type", "=", "qweb")], limit=1)
    if not view:
        _logger.info("Report %s not found, skipped", EXPORT_REPORT)
        return
    arch = (
        '<t t-name="%s">\n'
        '    <t t-call="account.report_invoice">\n'
        '        <t t-set="print_with_payments" t-value="True"/>\n'
        '        <t t-set="veco_export" t-value="True"/>\n'
        '    </t>\n'
        '</t>' % EXPORT_REPORT
    )
    cr.execute("SELECT arch_db FROM ir_ui_view WHERE id = %s", (view.id,))
    langs = set(cr.fetchone()[0] or {}) | {"en_US"}
    cr.execute(
        "UPDATE ir_ui_view SET arch_db = %s, active = TRUE WHERE id = %s",
        (json.dumps({lang: arch for lang in langs}), view.id),
    )
    # Same paper format as the national invoice
    Report = env["ir.actions.report"]
    export = Report.search([("report_name", "=", EXPORT_REPORT)], limit=1)
    national = Report.search([("report_name", "=", NATIONAL_REPORT)], limit=1)
    if export and national:
        export.paperformat_id = national.paperformat_id
    env.registry.clear_cache("templates")
    _logger.info("Report %s rewritten to the national invoice layout", EXPORT_REPORT)
