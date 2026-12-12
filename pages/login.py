import flet as ft
from components.ui import NAVY, BLUE, MUTED, WHITE, BORDER, button, notify
from services.auth_service import iniciar_sesion
from services.repository import repo


def build(page, success):
    user = ft.TextField(label='Usuario', value='admin' if repo.is_demo else '', width=340)
    pwd = ft.TextField(label='Contraseña', password=True, can_reveal_password=True,
                       value='admin123' if repo.is_demo else '', width=340)

    def submit(e):
        try:
            if not user.value or not pwd.value:
                raise ValueError('Ingresa usuario y contraseña.')
            result = iniciar_sesion(user.value.strip(), pwd.value)
            success(result)
        except Exception as exc:
            notify(page, str(exc), True)

    return ft.Container(content=ft.Column([
        ft.Text('SGV', size=52, weight=ft.FontWeight.BOLD, color=NAVY),
        ft.Text('SISTEMA DE GESTIÓN DE VENTAS', color=BLUE, weight=ft.FontWeight.BOLD, size=14),
        ft.Text('Ingresa tus credenciales para continuar', color=MUTED),
        ft.Container(height=15), user, pwd,
        ft.Container(width=340, content=button('Iniciar sesión', submit)),
        ft.Text('Modo demostración: admin / admin123' if repo.is_demo else 'Autenticación con API',
                color=MUTED, size=11)
    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=15),
        bgcolor=WHITE, padding=35, border_radius=16, border=ft.Border.all(1, BORDER),
        alignment=ft.Alignment.CENTER, width=440)