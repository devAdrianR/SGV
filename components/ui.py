"""Elementos visuales compartidos."""
import flet as ft

NAVY = '#14253F'
BLUE = '#2459A6'
BG = '#F3F6FA'
WHITE = '#FFFFFF'
TEXT = '#26364B'
MUTED = '#728096'
BORDER = '#E3E9F1'
GREEN = '#15805C'
RED = '#C44141'


def money(value):
    return '$' + f'{float(value):,.0f}'.replace(',', '.')


def button(title, callback, primary=True):
    cls = ft.FilledButton if primary else ft.OutlinedButton
    return ft.GestureDetector(mouse_cursor=ft.MouseCursor.CLICK,
                              content=cls(content=title, on_click=callback))


def heading(title, subtitle='', action=None):
    controls = [ft.Column([ft.Text(title, size=26, weight=ft.FontWeight.BOLD, color=NAVY),
                           ft.Text(subtitle, size=12, color=MUTED)], spacing=3, expand=True)]
    if action is not None:
        controls.append(action)
    return ft.Row(controls, alignment=ft.MainAxisAlignment.SPACE_BETWEEN)


def panel(controls, padding=18):
    return ft.Container(content=ft.Column(controls, spacing=14), bgcolor=WHITE,
                        border_radius=14, padding=padding, border=ft.Border.all(1, BORDER))


def stat(title, value, detail=''):
    return ft.Container(content=ft.Column([
        ft.Text(title, color=MUTED, size=12),
        ft.Text(str(value), size=24, weight=ft.FontWeight.BOLD, color=NAVY),
        ft.Text(detail, size=11, color=GREEN)], spacing=7), bgcolor=WHITE,
        padding=18, border_radius=12, border=ft.Border.all(1, BORDER), width=220)


def data_table(columns, records, formatter=None, actions=None):
    formatter = formatter or {}
    rows = []
    for record in records:
        cells = []
        for field, _label in columns:
            value = record.get(field, '')
            if field in formatter:
                value = formatter[field](value)
            cells.append(ft.DataCell(ft.Text(str(value), size=12, color=TEXT)))
        if actions:
            action_controls = []
            for name, cb in actions:
                action_controls.append(ft.GestureDetector(
                    mouse_cursor=ft.MouseCursor.CLICK,
                    content=ft.TextButton(
                        content=name,
                        on_click=lambda e, r=record, fn=cb: fn(r))))
            cells.append(ft.DataCell(ft.Row(action_controls, spacing=4)))
        rows.append(ft.DataRow(cells=cells))
    cols = [ft.DataColumn(ft.Text(label, weight=ft.FontWeight.BOLD, color=NAVY))
            for _, label in columns]
    if actions:
        cols.append(ft.DataColumn(ft.Text('Acciones', weight=ft.FontWeight.BOLD, color=NAVY)))
    return ft.Row([ft.DataTable(columns=cols, rows=rows, column_spacing=20)],
                  scroll=ft.ScrollMode.AUTO)


def limpiar_error(exc):
    texto = str(exc)
    for linea in texto.splitlines():
        if 'ORA-200' in linea:
            return linea.split(':', 1)[1].strip()
    if 'DPY-6005' in texto or '10061' in texto:
        return 'No hay conexión con la base de datos. Enciende Docker y el contenedor sgv-oracle.'
    if 'ORA-00001' in texto:
        return 'Ya existe un registro con ese valor único.'
    if 'ORA-02292' in texto:
        return 'No se puede eliminar: tiene registros asociados.'
    if 'ORA-02290' in texto or 'ORA-02291' in texto:
        return 'Algún dato no cumple las reglas de la base de datos.'
    return texto.splitlines()[0] if texto else 'Ocurrió un error.'


def notify(page, message, error=False):
    texto = limpiar_error(message) if error else str(message)
    page.show_dialog(ft.SnackBar(content=ft.Text(texto), bgcolor=RED if error else GREEN))


def show_form(page, title, fields, initial, save, extra=None, error=''):
    """fields: [(clave, etiqueta, tipo)] tipo=text/float/int/password/boolean/choice:a,b."""
    inputs = {}
    for key, label, kind in fields:
        default = initial.get(key, '')
        if kind.startswith('choice:'):
            options = [x.strip() for x in kind.partition(':')[2].split(',')]
            inputs[key] = ft.Dropdown(label=label, value=str(default or options[0]),
                                      options=[ft.DropdownOption(key=x, text=x) for x in options])
        elif kind == 'boolean':
            inputs[key] = ft.Checkbox(label=label, value=bool(default))
        else:
            inputs[key] = ft.TextField(label=label, value=str(default) if default is not None else '',
                                       password=kind == 'password',
                                       can_reveal_password=kind == 'password')
    mensaje = ft.Text(error, color=RED, size=12, visible=bool(error))   # error dentro del formulario

    def commit(e):
        try:                                       # 1) validar los campos
            values = {}
            for key, label, kind in fields:
                raw = inputs[key].value
                if kind == 'boolean':
                    values[key] = bool(raw)
                elif kind in ('float', 'int'):
                    if raw is None or not str(raw).strip():
                        raise ValueError(f'El campo {label} es obligatorio.')
                    number = float(str(raw).replace(',', '.'))
                    if number < 0:
                        raise ValueError(f'{label} no puede ser negativo.')
                    if kind == 'int' and not number.is_integer():
                        raise ValueError(f'{label} debe ser un número entero.')
                    values[key] = int(number) if kind == 'int' else round(number, 2)
                else:
                    values[key] = str(raw or '').strip()
                    if not values[key] and kind != 'password':
                        raise ValueError(f'El campo {label} es obligatorio.')
            if extra:
                extra(values)
        except Exception as exc:
            mensaje.value = limpiar_error(exc)
            mensaje.visible = True
            page.update()
            return                                 # el formulario sigue abierto
        page.pop_dialog()                          # 2) cerrar el formulario ANTES de guardar
        try:
            save(values)                           # 3) guardar (aquí llama a Oracle)
        except Exception as exc:                   # si falla, reabre con los datos y el error
            show_form(page, title, fields, values, save, extra, limpiar_error(exc))

    page.show_dialog(ft.AlertDialog(
        title=ft.Text(title), modal=True,
        content=ft.Container(content=ft.Column([mensaje] + list(inputs.values()),
                             scroll=ft.ScrollMode.AUTO, tight=True, spacing=12),
                             width=420, height=min(560, 90 * len(inputs) + 40)),
        actions=[ft.TextButton(content='Cancelar', on_click=lambda e: page.pop_dialog()),
                 button('Guardar', commit)]))


def confirm(page, title, detail, callback):
    def proceed(e):
        page.pop_dialog()
        callback()
    page.show_dialog(ft.AlertDialog(title=ft.Text(title), content=ft.Text(detail), modal=True,
                     actions=[ft.TextButton(content='Cancelar', on_click=lambda e: page.pop_dialog()),
                              button('Confirmar', proceed)]))