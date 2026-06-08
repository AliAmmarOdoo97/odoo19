# -*- coding: utf-8 -*-

from odoo import fields, models


class AddServiceSaleTaskLineWizard(models.TransientModel):
    _name = "add.service.sale.task.line"
    _description = "Add Service Sale Order Task Line"

    add_service_sale_task_wizard_id = fields.Many2one("add.service.sale.task",
                                                      string="Add Service Sale Order Task Wizard", ondelete="cascade",
                                                      required=True)
    company_id = fields.Many2one(related="add_service_sale_task_wizard_id.company_id", string="Company", readonly=True,
                                 store=True)
    product_id = fields.Many2one("product.product", string="Product", required=True,
                                 domain="[('type', '=', 'service'), ('sale_ok', '=', True), '|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    quantity = fields.Float(string="Quantity", default=1, required=True)

    def _prepare_sale_order_line(self, sale_order):
        vals = {
            "name": self.product_id.display_name,
            "product_id": self.product_id.id,
            "order_id": sale_order.id,
            "product_uom_qty": self.quantity
        }
        return vals


class AddServiceSaleTaskWizard(models.TransientModel):
    _name = "add.service.sale.task"
    _description = "Add Service Sale Order Task"

    line_ids = fields.One2many("add.service.sale.task.line", "add_service_sale_task_wizard_id", string="Lines")
    company_id = fields.Many2one("res.company", string="Company", required=True)

    def action_add_services(self):
        task = self.env["project.task"].browse(self._context.get("active_id", False))
        if not task.sale_line_id:
            return

        sale_order_line_obj = self.env["sale.order.line"]
        for line in self.line_ids:
            sale_order_line_obj.create(line._prepare_sale_order_line(task.sale_line_id.order_id))

        return True
