import flet as ft
import tempfile
import webbrowser
from pathlib import Path
from html import escape
from components.ui import heading, panel, data_table, money, notify
from services.repository import repo


def invoice_html(record):
    rows = ''.join('<tr><td>' + escape(str(x.get('producto', ''))) + '</td><td>' +
                   str(x.get('cantidad', 0)) + '</td><td>' + money(x.get('subtotal', 0)) + '</td></tr>'
                   for x in record.get('lineas', []))
    return f'''<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>Factura {escape(str(record['numero']))}</title>
    <style>body{{font:15px Arial;max-width:700px;margin:35px auto;color:#243653}}
    h1{{color:#14253f}}table{{width:100%;border-collapse:collapse}}td,th{{padding:12px;border-bottom:1px solid #ddd;text-align:left}}</style></head>
    <body><h1>SGV · Comprobante de demostración</h1><p>Factura: {escape(str(record['numero']))}</p>
    <p>Fecha: {escape(str(record['fecha']))}</p><p>Cliente ID: {escape(str(record.get('cliente_id') or 'Consumidor final'))}</p>
    <table><thead><tr><th>Producto</th><th>Cantidad</th><th>Subtotal</th></tr></thead>
    <tbody>{rows}</tbody></table><h2>Total: {money(record['total'])}</h2>
    <p>Método de pago: {escape(str(record.get('medio_pago', '')))}</p>
    <p>Documento de prueba, no es una factura electrónica ni tributaria válida.</p>
    <button onclick="window.print()">Imprimir</button></body></html>'''


def build(page, refresh):
    search = ft.TextField(label='Buscar por número, fecha o cliente', width=320)
    holder = ft.Column()

    def preview(record):
        def print_invoice(e):
            try:
                folder = Path(tempfile.gettempdir()) / 'sgv_comprobantes_demo'
                folder.mkdir(parents=True, exist_ok=True)
                path = folder / f"{record['numero']}.html"
                path.write_text(invoice_html(record), encoding='utf-8')
                webbrowser.open(path.as_uri())
                notify(page, 'Comprobante abierto en el navegador; usa Imprimir.')
            except Exception as exc:
                notify(page, exc, True)
        page.show_dialog(ft.AlertDialog(title=ft.Text(f"Detalle {record['numero']}"), modal=True,
            content=ft.Container(content=ft.Column([
                ft.Text(f"Fecha: {record['fecha']}"), ft.Text(f"Pago: {record['medio_pago']}"),
                data_table([('producto', 'Producto'), ('cantidad', 'Cantidad'),
                            ('subtotal', 'Subtotal')], record.get('lineas', []), {'subtotal': money}),
                ft.Text(f"Total: {money(record['total'])}", weight=ft.FontWeight.BOLD)],
                scroll=ft.ScrollMode.AUTO), width=550, height=350),
            actions=[ft.TextButton(content='Cerrar', on_click=lambda e: page.pop_dialog()),
                     ft.FilledButton(content='Imprimir comprobante', on_click=print_invoice)]))

    def reload(e=None):
        try:
            q = (search.value or '').lower()
            rows = [r for r in reversed(repo.all('facturas')) if q in str(r).lower()]
            holder.controls = [data_table([('numero', 'Factura'), ('fecha', 'Fecha'),
                        ('cliente_id', 'Cliente ID'), ('total', 'Total'), ('medio_pago', 'Pago')],
                        rows, {'total': money}, [('Ver / Imprimir', preview)])]
            page.update()
        except Exception as exc:
            notify(page, exc, True)

    search.on_change = reload
    reload()
    return ft.Column([heading('Facturación', 'Comprobantes y detalles de ventas'),
                      panel([search, holder])], scroll=ft.ScrollMode.AUTO, spacing=20, expand=True)
