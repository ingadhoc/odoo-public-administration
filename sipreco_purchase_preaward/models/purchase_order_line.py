##############################################################################
# For copyright and license notices, see __manifest__.py file in module root
# directory
##############################################################################
from odoo import fields, models


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    preaward = fields.Boolean(
        'Preadjudicada',
        copy=False,
        help='Línea elegida en la preadjudicación de la solicitud de compra.',
    )
    preaward_original_qty = fields.Float(
        'Cantidad ofertada',
        digits='Product Unit of Measure',
        readonly=True,
        copy=False,
        help='Cantidad de la oferta antes de ponerla en cero por quedar fuera de la preadjudicación.',
    )

    def get_preaward_offer_amount(self):
        """Subtotal of the offer as quoted, also once its quantity was zeroed."""
        self.ensure_one()
        if self.product_qty or not self.preaward_original_qty:
            return self.price_subtotal
        price = self.price_unit * (1 - (self.discount or 0.0) / 100.0)
        return self.taxes_id.compute_all(
            price, self.currency_id, self.preaward_original_qty,
            product=self.product_id, partner=self.order_id.partner_id)['total_excluded']
