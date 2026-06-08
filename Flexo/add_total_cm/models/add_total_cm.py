from odoo import models, fields,api
class SaleOrder(models.Model):
    _inherit = 'sale.order'
    total_cm = fields.Monetary(string='Total Cm',currency_field='empty_symbol')
    empty_symbol = fields.Many2one(
        'res.currency',
        string='Empty Symbol',
    )
    total_cm = fields.Monetary(string='Total Cm', currency_field='empty_symbol')
class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    @api.onchange('product_uom_qty')
    def add_value_to_total_cm(self):
        if self.order_id.ids:
            if self.product_uom.name == 'cm²':
                total_cm = self.product_uom_qty
                sale_order_obj = self.env['sale.order'].sudo().search([('id','=',self.order_id.ids[0])])
                sale_order_obj.write({'total_cm':total_cm})


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    empty_symbol = fields.Many2one(
        'res.currency',
        string='Empty Symbol',
    )
    total_cm = fields.Monetary(string='Total Cm', currency_field='empty_symbol')

    @api.model_create_multi
    def create(self, vals_list):
        print('vals',vals_list)

        sale_order_obj=self.env['sale.order'].sudo().search([('name','=',vals_list[0].get('origin'))])
        if sale_order_obj:
            vals_list[0]['total_cm']=sale_order_obj.total_cm
        return super().create(vals_list)

class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    @api.onchange('product_qty')
    def add_value_to_total_cm(self):
        total_cm = self.product_qty
        if self.product_uom.name == 'cm²':
            purchase_order_obj=self.env['purchase.order'].sudo().search([('id','=',self.order_id.ids[0])])
            purchase_order_obj.write({'total_cm':total_cm})

class AccountMove(models.Model):
    _inherit = 'account.move'

    empty_symbol = fields.Many2one(
        'res.currency',
        string='Empty Symbol',
    )
    total_cm = fields.Monetary(string='Total Cm', currency_field='empty_symbol')

    @api.model_create_multi
    def create(self, vals_list):
        for item in vals_list[0].get('invoice_line_ids'):
            get_uom = self.env['uom.uom'].sudo().search([('id','=',item[2].get('product_uom_id'))])
            if get_uom.name == 'cm²':
                vals_list[0]['total_cm'] = item[2].get('quantity')

        return super().create(vals_list)

class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    @api.onchange('quantity')
    def add_value_to_total_cm(self):
        total_cm = self.quantity
        if self.product_uom_id.name == 'cm²':
            if self.move_id.ids:
                move_order_obj=self.env['account.move'].sudo().search([('id','=',self.move_id.ids[0])])
                move_order_obj.write({'total_cm':total_cm})


