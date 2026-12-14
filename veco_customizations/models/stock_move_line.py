# Copyright 2026 Morwi Encoders Consulting SA de CV
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import api, models


class StockMoveLine(models.Model):
    _inherit = "stock.move.line"

    @api.model_create_multi
    def create(self, vals_list):
        """Las líneas capturadas a mano en un traslado (cantidad sin demanda)
        llegaban a guardarse con el movimiento pero sin el traslado; el traslado
        no las veía (picking.move_line_ids) y el "Vale de Salida de Materiales"
        salía vacío. Una línea con movimiento toma el traslado del movimiento."""
        lines = super().create(vals_list)
        lines._veco_set_picking_from_move()
        return lines

    def _veco_set_picking_from_move(self):
        for line in self.filtered(lambda ml: not ml.picking_id and ml.move_id.picking_id):
            line.picking_id = line.move_id.picking_id


class StockMove(models.Model):
    _inherit = "stock.move"

    def write(self, vals):
        res = super().write(vals)
        if vals.get("picking_id"):
            self.move_line_ids._veco_set_picking_from_move()
        return res
