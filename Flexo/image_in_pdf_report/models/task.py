# -*- coding: utf-8 -*-
import base64
import qrcode
from dateutil.relativedelta import relativedelta
from io import BytesIO
from odoo import models, fields


class Task(models.Model):
    _inherit = "project.task"

    def generate_qrcode_portal_task(self):
        qr_code = qrcode.QRCode(version=4, box_size=4, border=1)
        base_url = self.sudo().env['ir.config_parameter'].get_param('web.base.url')

        qr_code.add_data(base_url + self.get_portal_url())
        qr_code.make(fit=True)
        qr_img = qr_code.make_image()
        im = qr_img._img.convert("RGB")
        buffered = BytesIO()
        im.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode("ascii")

        return img_str

    def print_daily_mains_all_tasks_report(self, city_name=""):
        # tamplate_id = "customize_flexo.report_task_id_report"
        today = fields.Date.to_string(fields.Date.today() - relativedelta(days=1))
        report_action = self.env['ir.actions.report'].sudo()
        domain = [('processing_date', '>=', today + " 00:00:00"), ('processing_date', '<=', today + " 23:59:59")]
        if city_name == "istanbul":
            domain.append(('delivery_city', '=', 'istanbul'))
        if city_name == "gaziantep":
            domain.append(('delivery_city', '=', 'gazi_antep'))
        if city_name == "erbil":
            domain.append(('delivery_city', '=', 'erbil'))
        if city_name == "cairo":
            domain.append(('delivery_city', '=', 'cairo'))

        tasks = self.env['project.task'].search(domain)

        if tasks:
            # Generate the report and get the report content for the specific tasks
            content, content_type = report_action._render_qweb_pdf('image_in_pdf_report.action_print_pdf_with_image',
                                                                   tasks.ids)

            # Create a new attachment
            download_name = f"{today} {city_name} mains.pdf"
            attachment = self.env['ir.attachment'].create({
                'name': download_name,
                'type': 'binary',
                'datas': base64.encodebytes(content),
                'res_model': self._name,
                'res_id': self.id,
                'mimetype': 'application/pdf'
            })

            # Download the attachment
            return {
                'type': 'ir.actions.act_url',
                'url': '/web/content/%s?download=1' % attachment.id,
                'target': 'self',
            }
        return False
