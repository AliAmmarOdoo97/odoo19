/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.AccountStatementsReport = publicWidget.Widget.extend({
    selector: ".o_account_statements_report_editor_form",
    events: {
        "click [name='o_print_pdf_button']": "_submitPrintPdf",
        "click [name='o_print_excel_button']": "_submitPrintExcel",
    },

    _submitPrintPdf() {
        this.el.querySelector('input[name="print_type"]').value = "pdf";
        this.el.submit();
    },
    _submitPrintExcel() {
        this.el.querySelector('input[name="print_type"]').value = "xlsx";
        this.el.submit();
    },
});
