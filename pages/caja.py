import flet as ft
from components.ui import heading, panel, stat, money, button, data_table, show_form, notify, confirm
from services.repository import repo
from services.demo import store


def build(page, refresh):
    rows = repo.all('caja')
    opened = next((r for r in reversed(rows) if r.get('estado') == 'Abierta'), None)
    sales = repo.all('ventas')
    total = sum(r.get('total', 0) for r in sales if opened and r.get('caja_id') == opened['id'])

    def open_cash(e):
        show_form(page, 'Apertura de caja', [('monto_inicial', 'Monto inicial', 'float')],
                  {'monto_inicial': 0}, lambda v: (repo.cash_open(v['monto_inicial']),
                                                   notify(page, 'Caja abierta.'), refresh()))

    def close_cash(e):
        def execute():
            try:
                repo.cash_close()
                notify(page, 'Caja cerrada.')
                refresh()
            except Exception as exc:
                notify(page, exc, True)
        confirm(page, 'Cerrar caja', '¿Deseas registrar el cierre de esta caja?', execute)

    return ft.Column([heading('Caja', 'Apertura, cierre y control por jornada'),
        ft.Row([stat('Estado', 'Abierta' if opened else 'Cerrada'),
                stat('Monto inicial', money(opened['monto_inicial']) if opened else money(0)),
                stat('Ventas en caja', money(total))], wrap=True),
        panel([ft.Row([button('Abrir caja', open_cash) if not opened else
                       button('Cerrar caja', close_cash)]),
               ft.Text('Historial de aperturas y cierres', weight=ft.FontWeight.BOLD),
               data_table([('id', 'ID'), ('apertura', 'Apertura'), ('monto_inicial', 'Inicial'),
                           ('estado', 'Estado'), ('cierre', 'Cierre'), ('total_ventas', 'Ventas')],
                          list(reversed(rows)), {'monto_inicial': money, 'total_ventas': money})])],
        scroll=ft.ScrollMode.AUTO, spacing=20, expand=True)
