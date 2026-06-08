odoo.define("partner_ledger_currency_report.account_report", function (require) {
    "use strict";

    var accountReportsWidget = require("account_reports.account_report")["accountReportsWidget"]

    accountReportsWidget.include({
        render_searchview_buttons: function() {
            this._super.apply(this, arguments);

            var self = this;

            _.each(this.$searchview_buttons.find(".js_account_report_currency_choice_filter"), function(el) {
                var $el = $(el);

                 var options = _.filter(self.report_options.currencies, function(item){
                    return item.model == $el.data("model") && item.id.toString() == $el.data("id");
                });

                if(options.length > 0){
                    let option = options[0];
                    if(option.selected){
                        el.classList.add("selected");
                    }else{
                        el.classList.remove("selected");
                    }
                }
            });

            $(".js_account_report_currency_choice_filter", this.$searchview_buttons).click(function () {
                var $el = $(this);

                var options = _.filter(self.report_options.currencies, function(item){
                    return item.model == $el.data("model") && item.id.toString() == $el.data("id");
                });
                console.log("options",options)
                if(options.length > 0){
                    var selected_options = _.filter(self.report_options.currencies, function(item){
                        return item.model == $el.data("model") && item.id.toString() != $el.data("id") && item.selected;
                    });
                    if(selected_options.length > 0){
                        let selected_option = selected_options[0];
                        selected_option.selected = !selected_option.selected;
                    }

                    let option = options[0];
                    console.log("option",option)
                    option.selected = !option.selected;
                }

                self.reload();
            });
        }
    })

})