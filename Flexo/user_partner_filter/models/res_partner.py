from odoo import api, models
from odoo.osv import expression


class ResPartner(models.Model):
    _inherit = "res.partner"

    @api.model
    def _partner_filter_domain_for_user(self, user):
        """Build extra domain from user's allowed countries and tags."""
        allowed_countries = user.allowed_country_ids
        allowed_tags = user.allowed_category_ids
        has_countries = bool(allowed_countries)
        has_tags = bool(allowed_tags)

        if has_countries and has_tags:
            return expression.OR([
                [("country_id", "in", allowed_countries.ids)],
                [("category_id", "in", allowed_tags.ids)],
            ])
        if has_countries:
            return [("country_id", "in", allowed_countries.ids)]
        if has_tags:
            return [("category_id", "in", allowed_tags.ids)]
        return []

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, **kwargs):
        if not (self.env.su or self.env.is_superuser()):
            filter_domain = self._partner_filter_domain_for_user(self.env.user)
            if filter_domain:
                domain = expression.AND([domain, filter_domain])
        return super()._search(domain, offset=offset, limit=limit, order=order, **kwargs)
