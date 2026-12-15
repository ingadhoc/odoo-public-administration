import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Advance vouchers posted on v18 kept a residual on the advance account: settle them."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    lines = env['account.move.line'].with_context(active_test=False).search([
        ('display_type', '=', 'payment_term'),
        ('parent_state', '=', 'posted'),
        ('move_id.transaction_id.type_id.with_advance_payment', '=', True),
        ('amount_residual', '!=', 0.0),
    ]).filtered(lambda x: x._is_advance_term_line())
    _logger.info('Settling residual of %s advance voucher lines', len(lines))
    if not lines:
        return
    fnames = ['amount_residual', 'amount_residual_currency', 'reconciled']
    env.add_to_compute(lines._fields['amount_residual'], lines)
    lines.modified(fnames)
    env.flush_all()
