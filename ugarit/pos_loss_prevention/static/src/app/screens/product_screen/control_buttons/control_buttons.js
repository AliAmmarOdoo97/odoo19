/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import { NumberPopup } from "@point_of_sale/app/components/popups/number_popup/number_popup";
import { ControlButtons } from "@point_of_sale/app/screens/product_screen/control_buttons/control_buttons";
import { patch } from "@web/core/utils/patch";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";

patch(ControlButtons.prototype, {
    /**
     * Override clickDiscount to check permissions before showing the discount popup
     */
    async clickDiscount() {
        const cashier = this.pos.getCashier();
        const role = cashier._role || cashier.role || 'cashier';
        const config = this.pos.config;

        // Determine which permission set to use based on role
        let allowDiscount = false;
        let maxDiscount = 0;

        if (role === 'manager') {
            allowDiscount = config.discount_allow_manager ?? true;
            maxDiscount = config.discount_max_manager ?? 100;
        } else {
            // For cashier and other roles
            allowDiscount = config.discount_allow_cashier ?? true;
            maxDiscount = config.discount_max_cashier ?? 10;
        }

        // Check if manual discounts are allowed for this role
        if (!allowDiscount) {
            this.dialog.add(AlertDialog, {
                title: _t("Discount Not Allowed"),
                body: _t(
                    "You do not have permission to apply manual discounts. " +
                    "Please contact a manager for assistance."
                ),
            });
            return;
        }

        // Show discount popup with max discount as limit
        this.dialog.add(NumberPopup, {
            title: _t("Discount Percentage"),
            startingValue: Math.min(this.pos.config.discount_pc || 10, maxDiscount),
            getPayload: (num) => {
                const percent = Math.max(
                    0,
                    Math.min(100, this.env.utils.parseValidFloat(num.toString()))
                );

                // Validate discount percentage against max allowed
                if (percent > maxDiscount) {
                    this.dialog.add(AlertDialog, {
                        title: _t("Discount Exceeds Limit"),
                        body: _t(
                            "The discount percentage (%s%%) exceeds your maximum allowed discount of %s%%. " +
                            "Please enter a discount percentage within your allowed limit.",
                            percent.toFixed(2),
                            maxDiscount.toFixed(2)
                        ),
                    });
                    return;
                }

                this.applyDiscount(percent);
            },
        });
    },
});

