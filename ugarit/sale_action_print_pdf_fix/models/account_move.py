from odoo import models

_LOCALIZED_INVOICE_REPORTS = frozenset({
    "l10n_gcc_invoice.l10n_gcc_report_invoice_document",
    "l10n_ae.l10n_ae_report_invoice_document",
})


class AccountMove(models.Model):
    _inherit = "account.move"

    def _get_name_invoice_report(self):
        """Never return primary GCC/AE templates (they break under t-call)."""
        report = super()._get_name_invoice_report()
        if report in _LOCALIZED_INVOICE_REPORTS:
            return "account.report_invoice_document"
        return report

    def _get_cog_menu_print_report(self):
        """Same ir.actions.report as the form gear menu Print entries."""
        self.ensure_one()
        binding_actions = self.env["ir.actions.actions"].get_bindings(self._name).get("report", [])
        if not binding_actions:
            return self.env["account.move.send"]._get_default_pdf_report_id(self)

        reports = self.env["ir.actions.report"].browse([action["id"] for action in binding_actions])
        valid_ids = reports.get_valid_action_reports(self._name, self.ids)
        valid_reports = reports.filtered(lambda report: report.id in valid_ids)

        default_report = self.env["account.move.send"]._get_default_pdf_report_id(self)
        if default_report in valid_reports:
            return default_report

        invoice_reports = valid_reports.filtered("is_invoice_report")
        return invoice_reports[:1] or valid_reports[:1] or default_report

    def action_print_pdf(self):
        """Run the same report action as the gear menu Print item."""
        self.ensure_one()
        report = self._get_cog_menu_print_report()
        report_action = report.with_context(
            active_id=self.id,
            active_ids=self.ids,
            active_model=self._name,
        ).report_action(self, config=False)
        return self._get_action_with_base_document_layout_configurator(report_action)
