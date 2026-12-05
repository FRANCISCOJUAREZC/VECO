# -*- coding: utf-8 -*-
# Copyright 2026 Morwi Encoders Consulting SA de CV
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).
"""Studio invoice formats with the same layout as "Factura Nacional Veco".

"Factura Exportación" and the DVI formats are Studio copies that rendered old
Studio documents (hardcoded bank accounts, duplicated customer address,
broken columns). Their main template is rewritten to render the standard
invoice (``account.report_invoice``, the same path as "Factura Nacional
Veco", customized in report/account_move_templates.xml). The header, RFC and
bank account come from the invoice company, so the DVI formats print the DVI
data. ``veco_show_nit`` adds the customer NIT where the old format had it.
The old Studio documents are left untouched, only no longer called.

The bank account CLABEs were only typed in those old documents; they are
filled on the bank accounts when empty.
"""

import json
import logging

from odoo import api, SUPERUSER_ID

_logger = logging.getLogger(__name__)

NATIONAL_REPORT = "account.report_invoice_with_payments"
# report_name: print the customer NIT
REPORTS = {
    "account.report_invoice_with_payments_copy_6": True,  # Factura Exportación
    "account.report_invoice_with_payments_copy_6_copy_1": True,  # Factura Dolares DVI
    "account.report_invoice_with_payments_copy_6_copy_1_copy_1": True,  # Factura Dolares DVI copia
    "account.report_invoice_with_payments_copy_7_copy_1": False,  # Factura Nacional DVI
    "account.report_invoice_with_payments_copy_10": False,  # Factura Nacional DVI Rev2
}
# acc_number: CLABE (VECO MXN/USD, DVI MXN/USD)
CLABES = {
    "0445863201": "012180004458632015",
    "0445863228": "012180004458632280",
    "0445863171": "012180004458631715",
    "0115637910": "012180001156379107",
}


def _rewrite_reports(env):
    cr = env.cr
    View = env["ir.ui.view"].with_context(active_test=False)
    Report = env["ir.actions.report"]
    national = Report.search([("report_name", "=", NATIONAL_REPORT)], limit=1)
    for report_name, show_nit in REPORTS.items():
        view = View.search([("key", "=", report_name), ("type", "=", "qweb")], limit=1)
        if not view:
            _logger.info("Report %s not found, skipped", report_name)
            continue
        arch = (
            '<t t-name="%s">\n'
            '    <t t-call="account.report_invoice">\n'
            '        <t t-set="print_with_payments" t-value="True"/>\n'
            '%s'
            '    </t>\n'
            '</t>' % (
                report_name,
                '        <t t-set="veco_show_nit" t-value="True"/>\n' if show_nit else '',
            )
        )
        cr.execute("SELECT arch_db FROM ir_ui_view WHERE id = %s", (view.id,))
        langs = set(cr.fetchone()[0] or {}) | {"en_US"}
        cr.execute(
            "UPDATE ir_ui_view SET arch_db = %s, active = TRUE WHERE id = %s",
            (json.dumps({lang: arch for lang in langs}), view.id),
        )
        report = Report.search([("report_name", "=", report_name)], limit=1)
        if report and national:
            report.paperformat_id = national.paperformat_id
        _logger.info("Report %s rewritten to the national invoice layout", report_name)
    env.registry.clear_cache("templates")


def _fill_clabes(env):
    banks = env["res.partner.bank"].with_context(active_test=False).search(
        [("acc_number", "in", list(CLABES))])
    for bank in banks:
        if not bank.l10n_mx_edi_clabe:
            bank.l10n_mx_edi_clabe = CLABES[bank.acc_number]
            _logger.info("CLABE set on bank account %s", bank.acc_number)


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    _rewrite_reports(env)
    _fill_clabes(env)
