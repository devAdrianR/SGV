"""Pantalla CRUD reutilizable: filtros, edición, validación y estado."""
import flet as ft
from components.ui import heading, panel, button, data_table, show_form, confirm, notify, money
from services.repository import repo


class CrudPage:
    def __init__(self, page, refresh, kind, title, fields, columns, subtitle='', formatter=None,
                 state_field=None, state_is_active=True, on_view=None):
        self.page, self.refresh, self.kind = page, refresh, kind
        self.title, self.subtitle = title, subtitle
        self.fields, self.columns = fields, columns
        self.formatter = formatter or {}
        self.state_field, self.state_is_active, self.on_view = state_field, state_is_active, on_view

    def render(self):
        search = ft.TextField(label='Buscar por nombre, código o documento', width=340,
                              on_change=lambda e: update_rows())
        holder = ft.Column()

        def update_rows():
            try:
                rows = repo.all(self.kind)
                query = (search.value or '').casefold()
                rows = [x for x in rows if query in ' '.join(str(v) for k, v in x.items() if k != 'clave').casefold()]
                actions = [('Editar', edit)]
                if self.state_field:
                    actions.append(('Activar / desactivar', toggle))
                elif self.kind != 'usuarios':
                    actions.append(('Eliminar', erase))
                if self.on_view:
                    actions.append(('Historial', self.on_view))
                holder.controls = [ft.Text(f'{len(rows)} registros encontrados', size=12),
                                   data_table(self.columns, rows, self.formatter, actions)]
                self.page.update()
            except Exception as exc:
                notify(self.page, exc, True)

        def persist(values, ident=None):
            if self.kind == 'productos' and values['precio'] < values['costo']:
                raise ValueError('El precio de venta debe ser mayor o igual al costo.')
            if self.kind == 'clientes' and '@' in values.get('correo', ''):
                pass
            elif self.kind == 'clientes' and values.get('correo'):
                raise ValueError('El correo debe contener @.')
            if self.kind == 'usuarios' and not ident:
                if not values.get('clave'):
                    raise ValueError('La contraseña es obligatoria.')
            if ident:
                if self.kind == 'usuarios' and not values.get('clave'):
                    values.pop('clave', None)
                repo.update(self.kind, ident, values)
            else:
                repo.create(self.kind, values)
            notify(self.page, 'Registro guardado correctamente.')
            update_rows()

        def create(e):
            initial = {'activo': True, 'stock': 0, 'precio': 0, 'costo': 0}
            show_form(self.page, 'Nuevo registro: ' + self.title, self.fields, initial, persist)

        def edit(record):
            show_form(self.page, 'Editar registro', self.fields, record,
                      lambda values: persist(values, record['id']))

        def run(action, ok):
            try:
                action()
                update_rows()
                notify(self.page, ok)
            except Exception as exc:
                notify(self.page, exc, True)

        def toggle(record):
            active = not bool(record.get(self.state_field, True))
            confirm(self.page, 'Cambiar estado', '¿Deseas cambiar el estado de este registro?',
                    lambda: run(lambda: repo.update(self.kind, record['id'], {self.state_field: active}),
                                'Estado actualizado.'))

        def erase(record):
            confirm(self.page, 'Eliminar registro', '¿Seguro que deseas eliminar este registro?',
                    lambda: run(lambda: repo.delete(self.kind, record['id']), 'Registro eliminado.'))

        content = ft.Column([heading(self.title, self.subtitle, button('+ Nuevo', create)),
                             panel([ft.Row([search]), holder])], spacing=22, expand=True,
                             scroll=ft.ScrollMode.AUTO)
        update_rows()
        return content
