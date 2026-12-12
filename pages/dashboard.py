import flet as ft
from components.ui import heading, panel, stat, money, data_table, RED, MUTED
from services.repository import repo


def build(page, refresh):
    products = repo.all('productos')
    sales = repo.all('ventas')
    total = sum(x.get('total', 0) for x in sales)
    profit = total - sum(x.get('costo', 0) for x in sales)
    low = [x for x in products if x.get('activo', True) and x.get('stock', 0) <= x.get('stock_minimo', 10)]
    return ft.Column([
        heading('Panel de control', 'Indicadores generales del negocio'),
        ft.Row([stat('Ventas registradas', money(total), f'{len(sales)} transacciones'),
                stat('Productos activos', sum(bool(x.get('activo', True)) for x in products), 'Catálogo disponible'),
                stat('Ganancia bruta estimada', money(profit), 'Ventas menos costo registrado'),
                stat('Alertas de inventario', len(low), 'Stock igual o menor a 10')], wrap=True, spacing=12),
        panel([ft.Text('Productos con pocas existencias', weight=ft.FontWeight.BOLD),
               data_table([('nombre', 'Producto'), ('stock', 'Unidades')], low) if low
               else ft.Text('No hay productos con stock bajo.', color=MUTED)]),
        panel([ft.Text('Últimas ventas', weight=ft.FontWeight.BOLD),
               data_table([('id', 'N.º'), ('fecha', 'Fecha'), ('total', 'Total')],
                          list(reversed(sales))[:8], {'total': money})])
    ], scroll=ft.ScrollMode.AUTO, spacing=20, expand=True)
