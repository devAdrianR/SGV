import flet as ft
from components.ui import heading, panel, button, money, data_table, notify, confirm
from services.repository import repo


def build(page, refresh):
    cart = {}
    product_search = ft.TextField(label='Buscar producto', width=270)
    quantity = ft.TextField(label='Cantidad', value='1', width=110)
    products_panel = ft.Column()
    cart_panel = ft.Column()
    client = ft.Dropdown(label='Cliente', width=260)
    method = ft.Dropdown(label='Método de pago', width=220, value='Efectivo',
                         options=[ft.DropdownOption(key=v, text=v) for v in ['Efectivo', 'Tarjeta', 'Transferencia']])

    def update():
        try:
            products = repo.all('productos')
            q = (product_search.value or '').casefold()
            available = [p for p in products if p['activo'] and q in (p['nombre'] + str(p['id'])).casefold()]
            products_panel.controls = [data_table([('id', 'ID'), ('nombre', 'Producto'), ('precio', 'Precio'),
                ('stock', 'Disponibles')], available, {'precio': money}, [('Agregar', add)])]
            lines = []
            for pid, qty in cart.items():
                product = next((p for p in products if p['id'] == pid), None)
                if product:
                    lines.append({'id': pid, 'nombre': product['nombre'], 'cantidad': qty,
                                  'subtotal': product['precio'] * qty})
            total = sum(x['subtotal'] for x in lines)
            cart_panel.controls = [data_table([('nombre', 'Producto'), ('cantidad', 'Cantidad'),
                                               ('subtotal', 'Subtotal')], lines,
                                              {'subtotal': money}, [('Quitar 1', remove)]),
                                   ft.Text('TOTAL: ' + money(total), size=23, weight=ft.FontWeight.BOLD)]
            customers = repo.all('clientes')
            client.options = [ft.DropdownOption(key=str(c['id']), text=c['nombre']) for c in customers]
            if client.value is None and customers:
                client.value = str(customers[0]['id'])
            page.update()
        except Exception as exc:
            notify(page, exc, True)

    def add(product):
        try:
            qty = int(str(quantity.value).strip())
        except ValueError:
            notify(page, 'La cantidad debe ser un número entero.', True)
            return
        if qty <= 0:
            notify(page, 'La cantidad debe ser mayor que cero.', True)
            return
        if cart.get(product['id'], 0) + qty > product['stock']:
            notify(page, f"Solo hay {product['stock']} unidades disponibles.", True)
            return
        cart[product['id']] = cart.get(product['id'], 0) + qty
        update()

    def remove(record):
        pid = record['id']
        cart[pid] -= 1
        if cart[pid] <= 0:
            del cart[pid]
        update()

    def checkout(e):
        def go():
            try:
                sale = repo.sell(cart, int(client.value or 0) or None, method.value)
                cart.clear()
                notify(page, f"Venta #{sale.get('id', '')} registrada correctamente.")
                update()
            except Exception as exc:
                notify(page, exc, True)
        if not cart:
            notify(page, 'El carrito está vacío.', True)
            return
        confirm(page, 'Confirmar venta', '¿Deseas finalizar esta venta y descontar el inventario?', go)

    product_search.on_change = lambda e: update()
    update()
    return ft.Column([heading('Punto de venta', 'Selecciona productos y confirma cada operación'),
                      panel([ft.Text('Catálogo disponible', size=18, weight=ft.FontWeight.BOLD),
                             ft.Row([product_search, quantity]), products_panel]),
                      panel([ft.Text('Carrito de compras', size=18, weight=ft.FontWeight.BOLD),
                             cart_panel, ft.Row([client, method], wrap=True),
                             button('Confirmar venta', checkout)])],
                     scroll=ft.ScrollMode.AUTO, spacing=18, expand=True)