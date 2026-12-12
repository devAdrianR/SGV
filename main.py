"""SGV: interfaz de escritorio Flet con repositorio intercambiable."""
import flet as ft
from components.ui import NAVY, BLUE, BG, WHITE, BORDER, MUTED, notify
from services.repository import repo
from services.api import client
from pages import login, dashboard, productos, clientes, inventario, ventas, facturacion, caja, reportes, usuarios

SECTIONS = [
    ('Dashboard', dashboard), ('Productos', productos), ('Clientes', clientes),
    ('Inventario', inventario), ('Punto de venta', ventas), ('Facturación', facturacion),
    ('Caja', caja), ('Reportes', reportes), ('Usuarios', usuarios),
]


def main(page: ft.Page):
    page.title = 'SGV · Sistema de Gestión de Ventas'
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = BG
    page.padding = 0
    page.window.width = 1350
    page.window.height = 850
    page.window.min_width = 760
    page.window.min_height = 550
    state = {'user': None, 'section': 'Dashboard', 'menu': True}

    def login_success(user):
        state['user'] = user
        state['section'] = 'Dashboard'
        show()

    def logout(e):
        state['user'] = None
        client.token = None
        show()

    def navigate(section):
        state['section'] = section
        show()

    def toggle_menu(e):
        state['menu'] = not state['menu']
        show()

    def show():
        page.clean()
        if not state['user']:
            page.add(ft.Container(content=login.build(page, login_success),
                                  alignment=ft.Alignment.CENTER, expand=True))
            page.update()
            return
        narrow = (page.width or 1200) < 980
        sidebar_width = 76 if narrow or not state['menu'] else 225
        navs = []
        for title, _module in SECTIONS:
            selected = state['section'] == title
            label = title if sidebar_width > 100 else title[:2].upper()
            navs.append(ft.Container(content=ft.TextButton(content=label,
                on_click=lambda e, name=title: navigate(name)),
                bgcolor='#294367' if selected else NAVY, padding=3, border_radius=8))
        sidebar = ft.Container(content=ft.Column([
            ft.Text('SGV' if sidebar_width > 100 else 'S', size=29,
                    weight=ft.FontWeight.BOLD, color=WHITE),
            ft.Text('GESTIÓN COMERCIAL' if sidebar_width > 100 else '●', size=10, color='#B9CADF'),
            ft.Divider(color='#3B5171'),
            ft.Column(navs, scroll=ft.ScrollMode.AUTO, expand=True, spacing=5),
            ft.Text('DEMO' if repo.is_demo else 'API', color='#B9CADF', size=11),
        ], spacing=15), bgcolor=NAVY, padding=16, width=sidebar_width)
        current = next(m for key, m in SECTIONS if key == state['section'])
        try:
            body = current.build(page, show)
        except Exception as exc:
            body = ft.Column([ft.Text('No se pudo cargar el módulo.', color='#C44141'),
                              ft.Text(str(exc))])
        header = ft.Container(content=ft.Row([
            ft.TextButton(content='☰', on_click=toggle_menu),
            ft.Text(state['section'], weight=ft.FontWeight.BOLD, size=17, color=NAVY, expand=True),
            ft.Text(state['user'].get('nombre', 'Usuario'), color=MUTED, size=12),
            ft.TextButton(content='Salir', on_click=logout)],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            bgcolor=WHITE, padding=12, border=ft.Border.only(bottom=ft.BorderSide(1, BORDER)))
        page.add(ft.Row([sidebar, ft.Column([header, ft.Container(content=body, padding=20,
                        expand=True)], spacing=0, expand=True)],
                        spacing=0, expand=True, vertical_alignment=ft.CrossAxisAlignment.STRETCH))
        page.update()

    page.window.on_event = lambda e: show() if state['user'] and str(getattr(e, 'type', '')).lower().endswith('resize') else None
    show()


if __name__ == '__main__':
    ft.run(main)
