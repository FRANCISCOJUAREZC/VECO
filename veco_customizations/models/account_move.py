# Copyright 2026 Morwi Encoders Consulting SA de CV
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import models


class AccountMove(models.Model):
    _inherit = "account.move"

    def _compute_l10n_mx_edi_payment_policy(self):
        """l10n_mx_edi vacía la política de pago (PUE/PPD) en los documentos
        que no se timbran (facturas de proveedor). Como el cálculo depende de
        la fecha de vencimiento, que se recalcula al guardar, el valor capturado
        se perdía. En documentos de compra se conserva lo que puso el usuario."""
        previous = {move: move.l10n_mx_edi_payment_policy for move in self}
        res = super()._compute_l10n_mx_edi_payment_policy()
        for move in self:
            if (
                not move.l10n_mx_edi_payment_policy
                and previous[move]
                and move.is_purchase_document(include_receipts=True)
            ):
                move.l10n_mx_edi_payment_policy = previous[move]
        return res
