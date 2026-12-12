import flet as ft
import csv
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from components.ui import heading, panel, button, money, data_table, stat, notify
from services.repository import repo


def build(page, refresh):
    sales = repo.all('ventas')
    products = repo.all('productos')
    by_day = defaultdict(float)
    by_month = defaultdict(float)
    best = defaultdict(int)
    for row in sales:
        date = str(row.get('fecha', ''))
        by_day[date[:10]] += row['total']
        by_month[date[:7]] += row['total']
        for line in row.get('lineas', []):
            best[line['producto']] += line['cantidad']
    daily = [{'periodo': k, 'total': v} for k, v in sorted(by_day.items(), reverse=True)]
    monthly = [{'periodo': k, 'total': v} for k, v in sorted(by_month.items(), reverse=True)]
    ranking = [{'producto': k, 'unidades': v} for k, v in sorted(best.items(), key=lambda x: -x[1])]
    inventory = [{'producto': p['nombre'], 'stock': p['stock'], 'valor': p['costo'] * p['stock']}
                 for p in products]
    total = sum(s['total'] for s in sales)
    margin = total - sum(s.get('costo', 0) for s in sales)

    def export(e):
        try:
            folder = Path.home() / 'Documents' / 'SGV_reportes'
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / f"reporte_{datetime.now():%Y%m%d_%H%M%S}.csv"
            with open(path, 'w', newline='', encoding='utf-8-sig') as file:
                writer = csv.writer(file, delimiter=';')
                writer.writerow(['Reporte SGV', 'Datos del modo activo'])
                for title, rows in [('Ventas diarias', daily), ('Ventas mensuales', monthly),
                                    ('Productos más vendidos', ranking), ('Inventario', inventory)]:
                    writer.writerow([])
                    writer.writerow([title])
                    if rows:
                        writer.writerow(rows[0].keys())
                        writer.writerows([r.values() for r in rows])
                writer.writerow(['Ganancia bruta estimada', margin])
            notify(page, 'CSV guardado en: ' + str(path))
        except Exception as exc:
            notify(page, exc, True)

    def chart(title, rows):
        maximum = max((x.get('total', 0) for x in rows), default=0)
        return panel([ft.Text(title, weight=ft.FontWeight.BOLD),
                      *[ft.Row([ft.Text(x['periodo'], width=110, size=11),
                                ft.ProgressBar(value=(x['total'] / maximum if maximum else 0), width=230),
                                ft.Text(money(x['total']), size=11)]) for x in rows[:7]]]
                      if rows else [ft.Text(title), ft.Text('Todavía no hay datos para graficar.')])

    return ft.Column([heading('Reportes', 'Análisis básico de ventas, inventario y rentabilidad',
                              button('Exportar CSV', export)),
        ft.Row([stat('Ventas acumuladas', money(total)),
                stat('Ganancia bruta estimada', money(margin)),
                stat('Valor inventario (costo)', money(sum(x['valor'] for x in inventory)))], wrap=True),
        chart('Ventas por día', daily), chart('Ventas por mes', monthly),
        panel([ft.Text('Productos más vendidos', weight=ft.FontWeight.BOLD),
               data_table([('producto', 'Producto'), ('unidades', 'Unidades')], ranking)]),
        panel([ft.Text('Valor del inventario', weight=ft.FontWeight.BOLD),
               data_table([('producto', 'Producto'), ('stock', 'Unidades'), ('valor', 'Costo total')],
                          inventory, {'valor': money})])], scroll=ft.ScrollMode.AUTO,
        spacing=20, expand=True)
