import flet as ft
from components.ui import heading, panel, button, data_table, show_form, notify
from services.repository import repo


def build(page, refresh):
    holder = ft.Column()
    search = ft.TextField(label='Filtrar movimientos', width=320)

    def reload(e=None):
        try:
            rows = list(reversed(repo.all('inventario')))
            q = (search.value or '').lower()
            rows = [r for r in rows if q in str(r).lower()]
            holder.controls = [ft.Text(f'{len(rows)} movimientos'),
                data_table([('fecha', 'Fecha'), ('producto', 'Producto'), ('tipo', 'Tipo'),
                            ('cantidad', 'Cantidad'), ('antes', 'Antes'), ('despues', 'Después'),
                            ('detalle', 'Detalle')], rows)]
            page.update()
        except Exception as exc:
            notify(page, exc, True)

    def guardar(v):
        pid = int(str(v['producto']).split(' ')[0])      # "3 · Arroz" -> 3
        repo.inventory(pid, v['tipo'], v['cantidad'], v['detalle'])
        notify(page, 'Movimiento registrado.')
        reload()

    def movement(e):
        try:
            products = [p for p in repo.all('productos') if p.get('activo', True)]
            if not products:
                raise ValueError('Registra un producto antes de crear movimientos.')
            opciones = ','.join(f"{p['id']} · {p['nombre'].replace(',', ' ')}" for p in products)
            show_form(page, 'Registrar movimiento',
                [('producto', 'Producto', 'choice:' + opciones),
                 ('tipo', 'Tipo de movimiento', 'choice:Entrada,Salida,Ajuste'),
                 ('cantidad', 'Cantidad (ajuste = stock final)', 'int'),
                 ('detalle', 'Motivo u observación', 'text')], {}, guardar)
        except Exception as exc:
            notify(page, exc, True)

    search.on_change = reload
    reload()
    return ft.Column([heading('Inventario', 'Entradas, salidas, ajustes y trazabilidad',
                              button('+ Movimiento', movement)),
                      panel([search, holder])], spacing=20, scroll=ft.ScrollMode.AUTO, expand=True)