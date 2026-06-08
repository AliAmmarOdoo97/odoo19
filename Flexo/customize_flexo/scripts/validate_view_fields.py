# -*- coding: utf-8 -*-
"""Scan views for fields missing on Odoo 19 models."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CUSTOM_ROOT = Path(__file__).resolve().parents[2]  # flexo19
MODULE = Path(__file__).resolve().parents[1]  # customize_flexo
ODOO19 = Path(r"C:\Odoo19.0e\server\odoo\addons")

MAIL_THREAD_FIELDS = {
    "message_follower_ids",
    "activity_ids",
    "message_ids",
    "message_partner_ids",
    "message_needaction",
    "message_has_error",
    "message_attachment_count",
    "activity_user_id",
    "activity_type_id",
    "activity_date_deadline",
    "my_activity_date_deadline",
}

SUBMODEL_MAP = {
    "order_line": "sale.order.line",
    "invoice_line_ids": "account.move.line",
    "line_ids": "account.move.line",
    "move_ids": "stock.move",
    "move_line_ids": "stock.move.line",
    "product_variant_line_ids": "machine.product.variant.line",
    "cylinder_line_ids": "machine.cylinder.line",
    "lpi_line_ids": "machine.lpi.line",
    "anilox_line_ids": "machine.anilox.line",
    "product_variant_vendor_pricelist_ids": "machine.product.variant.vendor.pricelist",
    "color_line_ids": "sale.order.color.line",
    "pantone_line_ids": "sale.order.pantone.line",
    "machine_ids": "res.partner.machine.line",
    "checklist_line_ids": "project.checklist.line",
    "separation_document_ids": "project.task.separation.document",
}


def fields_from_py(paths):
    fields = set()
    pat = re.compile(r"^\s+([a-z_][a-z0-9_]*)\s*=\s*fields\.", re.M)
    for p in paths:
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        fields.update(pat.findall(text))
    return fields


def collect_model_files(model, search_roots):
    files = []
    model_file = model.replace(".", "_")
    for root in search_roots:
        if not root.exists():
            continue
        for p in root.rglob("models/*.py"):
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if (
                f'_name = "{model}"' in text
                or f"_name = '{model}'" in text
                or f'_inherit = "{model}"' in text
                or f"_inherit = '{model}'" in text
                or f'_inherit = ["{model}"' in text
                or f"_inherit = ['{model}'" in text
                or (f"_inherit" in text and model in text and model_file in p.name)
            ):
                files.append(p)
    return list(set(files))


MODEL_CACHE = {}
SEARCH_ROOTS = None


def get_search_roots():
    global SEARCH_ROOTS
    if SEARCH_ROOTS is None:
        roots = [CUSTOM_ROOT]
        if ODOO19.exists():
            roots.append(ODOO19)
        SEARCH_ROOTS = roots
    return SEARCH_ROOTS


def get_fields_for_model(model):
    if model not in MODEL_CACHE:
        MODEL_CACHE[model] = fields_from_py(collect_model_files(model, get_search_roots()))
    return MODEL_CACHE[model]


def model_has_mail_thread(model):
    for p in collect_model_files(model, get_search_roots()):
        text = p.read_text(encoding="utf-8", errors="ignore")
        if "mail.thread" in text or "mail.activity.mixin" in text:
            return True
    return False


def field_exists(model, fname):
    if fname in get_fields_for_model(model):
        return True
    if fname in MAIL_THREAD_FIELDS and model_has_mail_thread(model):
        return True
    return False


def walk_arch(arch_el, model, xml_path, rec_id, issues):
    for child in list(arch_el):
        if child.tag == "field":
            fname = child.get("name")
            if fname and fname not in ("arch", "type"):
                if not field_exists(model, fname):
                    issues.append((xml_path, rec_id, model, fname))
            sub = SUBMODEL_MAP.get(fname)
            if sub and len(child):
                walk_arch(child, sub, xml_path, rec_id, issues)
        elif child.tag in (
            "form", "list", "tree", "kanban", "graph", "calendar", "search",
            "group", "page", "sheet", "notebook", "xpath", "div",
        ):
            walk_arch(child, model, xml_path, rec_id, issues)


def scan_module(module_path):
    issues = []
    views_dir = module_path / "views"
    if not views_dir.exists():
        return issues
    for xml_path in sorted(views_dir.rglob("*.xml")):
        if xml_path.name == "portal_templates.xml":
            continue
        try:
            tree = ET.parse(xml_path)
        except ET.ParseError as e:
            issues.append((str(xml_path), "?", "PARSE", str(e)))
            continue
        for rec in tree.getroot().iter("record"):
            if rec.get("model") != "ir.ui.view":
                continue
            view_model = arch = None
            rec_id = rec.get("id", "?")
            for f in rec.findall("field"):
                if f.get("name") == "model":
                    view_model = (f.text or "").strip()
                elif f.get("name") == "arch":
                    arch = f
            if view_model and arch is not None:
                walk_arch(arch, view_model, str(xml_path), rec_id, issues)
    return issues


def main():
    modules = [MODULE]
    if len(sys.argv) > 1:
        modules = [Path(p) for p in sys.argv[1:]]
    else:
        modules = [p for p in CUSTOM_ROOT.iterdir() if (p / "__manifest__.py").exists()]

    all_issues = []
    for mod in modules:
        all_issues.extend(scan_module(mod))

    seen = set()
    for xml_path, rec_id, model, fname in sorted(all_issues):
        key = (xml_path, model, fname)
        if key in seen:
            continue
        seen.add(key)
        print(f"{xml_path}|{rec_id}|{model}|{fname}")
    return 0 if not all_issues else 1


if __name__ == "__main__":
    sys.exit(main())
