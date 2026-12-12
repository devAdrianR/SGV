import flet as ft
from components.crud import CrudPage
from components.ui import money, notify
from services.repository import repo


def build(page, refresh):
    def history(client):
        try:
            # ventas del cliente (por ahora vienen de DEMO)
            sales = [x for x in repo.all('ventas') if x.get('cliente_id') == client['id']]
            page.show_dialog(ft.AlertDialog(
                title=ft.Text('Compras: ' + client['nombre']),
                content=ft.Container(content=ft.Column([
                    ft.Text(f"Venta #{x['id']} · {x['fecha']} · {money(x['total'])}")
                    for x in sales] or [ft.Text('Sin compras registradas.')],
                    scroll=ft.ScrollMode.AUTO), width=430, height=230),
                actions=[ft.TextButton(content='Cerrar', on_click=lambda e: page.pop_dialog())]))
        except Exception as exc:
            notify(page, exc, True)

    return CrudPage(page, refresh, 'clientes', 'Clientes',
        # Formulario
        [('nombre', 'Nombre completo', 'text'), ('documento', 'Documento', 'text'),
         ('telefono', 'Teléfono', 'text'), ('correo', 'Correo electrónico', 'text'),
         ('direccion', 'Dirección', 'text')],
        # Tabla
        [('id', 'ID'), ('nombre', 'Cliente'), ('documento', 'Documento'),
         ('telefono', 'Teléfono'), ('correo', 'Correo'), ('direccion', 'Dirección')],
        'Información de clientes e historial de compras', on_view=history).render()