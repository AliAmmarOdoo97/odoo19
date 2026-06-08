/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { PosOrderAccounting } from "@point_of_sale/app/models/accounting/pos_order_accounting";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { _t } from "@web/core/l10n/translation";

patch(PosStore.prototype, {
    /**
     * Override processServerData to safely handle pricelist currency_id when use_pricelist is enabled
     * Fixes pricelists BEFORE calling super to prevent currency_id undefined errors
     */
    async processServerData() {
        // PRE-FIX: Ensure pricelists have valid currency_id BEFORE calling super
        // This prevents the error "Cannot read properties of undefined (reading 'currency_id')"
        if (this.data && this.data.models) {
            // Get config currency first
            const configModel = this.data.models["pos.config"];
            let configCurrency = null;
            
            if (configModel && typeof configModel.getFirst === 'function') {
                const configData = configModel.getFirst();
                if (configData && configData.currency_id) {
                    configCurrency = configData.currency_id;
                }
            }
            
            // Fix pricelists if config currency is available
            if (configCurrency) {
                const pricelistModel = this.data.models["product.pricelist"];
                if (pricelistModel && typeof pricelistModel.getAll === 'function') {
                    try {
                        const pricelists = pricelistModel.getAll();
                        for (const pricelist of pricelists) {
                            // Fix pricelists that have undefined or invalid currency_id
                            if (pricelist) {
                                // Check if currency_id is undefined, null, or an object without id
                                let needsFix = false;
                                
                                if (!pricelist.currency_id) {
                                    needsFix = true;
                                } else if (typeof pricelist.currency_id === 'object') {
                                    // Check if it's an array (shouldn't be, but just in case)
                                    if (Array.isArray(pricelist.currency_id)) {
                                        needsFix = true;
                                    } else if (!pricelist.currency_id.id && !pricelist.currency_id[0]) {
                                        // Not a valid Many2one record
                                        needsFix = true;
                                    }
                                } else if (typeof pricelist.currency_id === 'number' && pricelist.currency_id === 0) {
                                    needsFix = true;
                                }
                                
                                if (needsFix) {
                                    // Assign the config currency to the pricelist
                                    // Ensure we assign it in the same format (could be [id, name] or object)
                                    if (Array.isArray(configCurrency)) {
                                        pricelist.currency_id = configCurrency;
                                    } else if (typeof configCurrency === 'object' && configCurrency.id) {
                                        pricelist.currency_id = [configCurrency.id, configCurrency.name || configCurrency.id];
                                    } else {
                                        pricelist.currency_id = configCurrency;
                                    }
                                    console.warn(`Fixed pricelist ${pricelist.id || pricelist.name || 'unknown'}: assigned currency_id from config`);
                                }
                            }
                        }
                    } catch (error) {
                        console.warn("Error pre-fixing pricelists:", error);
                    }
                }
            }
        }
        
        // Now call super - it should work now that pricelists are fixed
        try {
            await super.processServerData(...arguments);
        } catch (error) {
            // Fallback error handling in case something else goes wrong
            if (error.message && (error.message.includes("currency_id") || error.message.includes("Cannot read properties"))) {
                console.error("Error in processServerData after pre-fix:", error);
            }
            throw error;
        }
        
        // Post-process: Ensure all pricelists still have valid currency_id after successful processing
        if (this.config && this.config.use_pricelist && this.config.currency_id) {
            const pricelistModel = this.models?.["product.pricelist"];
            if (pricelistModel && typeof pricelistModel.getAll === 'function') {
                try {
                    const pricelists = pricelistModel.getAll();
                    for (const pricelist of pricelists) {
                        // Ensure pricelist has valid currency_id
                        if (pricelist) {
                            const needsFix = !pricelist.currency_id || 
                                           (typeof pricelist.currency_id === 'object' && !pricelist.currency_id.id);
                            if (needsFix) {
                                pricelist.currency_id = this.config.currency_id;
                            }
                        }
                    }
                } catch (error) {
                    console.warn("Error post-processing pricelists:", error);
                }
            }
        }
    },

    /**
     * Override applyDiscount to validate discount percentage against role permissions
     */
    async applyDiscount(percent, order = this.getOrder()) {
        const cashier = this.getCashier();
        const role = cashier._role || cashier.role || 'cashier';
        const config = this.config;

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

        // If validation passes, call the original method
        return await super.applyDiscount(percent, order);
    },
});

/**
 * Patch PosOrderAccounting._computeAllPrices to handle undefined currency/company
 * This prevents "Cannot read properties of undefined (reading 'currency_id')" errors
 * that occur during order setup when config data is not yet fully loaded.
 */
patch(PosOrderAccounting.prototype, {
    _computeAllPrices(opts = {}) {
        const currency = this.currency;
        const company = this.company;
        
        // Safety check: If currency or company is not available, return early with empty data
        // This prevents errors during order setup when config is not yet fully loaded
        if (!currency || !company || !company.currency_id) {
            console.warn("PosOrderAccounting._computeAllPrices: currency or company not available yet, returning empty data");
            const lines = opts.lines || this.lines || [];
            const documentSign = this.isRefund ? -1 : 1;
            
            return {
                taxDetails: {
                    currency_id: null,
                    currency_pd: 0,
                    company_currency_id: null,
                    company_currency_pd: 0,
                    has_tax_groups: false,
                    subtotals: [],
                    base_amount_currency: 0.0,
                    base_amount: 0.0,
                    tax_amount_currency: 0.0,
                    tax_amount: 0.0,
                    total_amount_currency: 0.0,
                    total_amount: 0.0,
                    order_sign: documentSign,
                    total_amount_no_rounding: 0.0,
                },
                baseLines: [],
                baseLineByLineUuids: {},
            };
        }
        
        // Call the original method with valid currency and company
        return super._computeAllPrices(opts);
    },
});

