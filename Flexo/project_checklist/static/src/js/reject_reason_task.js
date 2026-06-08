/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";

// Portal reject form: plain textarea (wysiwyg loader removed in Odoo 19).
publicWidget.registry.RejectReasonTask = publicWidget.Widget.extend({
    selector: ".o_customer_reject_task_editor_form",
});
