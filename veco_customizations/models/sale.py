# -*- coding: utf-8 -*-
# © 2020 Morwi Encoders Consulting SA DE CV
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _get_protected_fields(self):
        """ Method Overriden in order to avoid a error msg when the sale order is locked"""
        return []

    def _get_invoice_grouping_keys(self):
        """Group orders of the same customer in one invoice even if their
        delivery addresses differ, as it worked in Odoo 15."""
        return [key for key in super()._get_invoice_grouping_keys() if key != "partner_shipping_id"]
