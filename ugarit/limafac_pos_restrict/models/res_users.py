from odoo import fields, models, api


class ResUsers(models.Model):
    _inherit = 'res.users'

    pos_config_ids = fields.Many2many(
        comodel_name='pos.config',
        string='Allowed POS',
        help="Allowed Points of Sales for the user. POS managers don't have restrictions and can use all POS.",
    )

    def write(self, values):
        return super(ResUsers, self).write(values)

    @api.model
    def _clean_restricted_pos_group(self):
        """Clean up old Restricted POS User group and related rules to fix upgrade error."""
        try:
            group = self.env['res.groups'].search([('name', '=', 'Restricted POS User')], limit=1)
            if not group:
                return

            self.env.cr.execute("""
                DELETE FROM rule_group_rel WHERE group_id = %s
            """, (group.id,))
            group.unlink()
        except Exception:
            pass
