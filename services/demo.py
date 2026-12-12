"""Datos de demostración en memoria. Se reinician al cerrar la aplicación."""
from copy import deepcopy
from datetime import datetime, timedelta

TODAY = datetime.now().strftime('%Y-%m-%d')
SEED = {
    'productos': [
        {'id': 1, 'nombre': 'Café molido 500 g', 'categoria': 'Alimentos', 'precio': 18500., 'costo': 12200., 'stock': 36, 'activo': True},
        {'id': 2, 'nombre': 'Arroz 1 kg', 'categoria': 'Alimentos', 'precio': 6200., 'costo': 4400., 'stock': 80, 'activo': True},
        {'id': 3, 'nombre': 'Aceite vegetal 900 ml', 'categoria': 'Alimentos', 'precio': 11900., 'costo': 8900., 'stock': 7, 'activo': True},
        {'id': 4, 'nombre': 'Jabón líquido 1 L', 'categoria': 'Aseo', 'precio': 14500., 'costo': 10000., 'stock': 24, 'activo': True},
        {'id': 5, 'nombre': 'Galletas integrales', 'categoria': 'Snacks', 'precio': 4900., 'costo': 2800., 'stock': 50, 'activo': True},
    ],
    'clientes': [
        {'id': 1, 'nombre': 'María Rodríguez', 'documento': '1000123456', 'telefono': '3001234567', 'correo': 'maria@ejemplo.com'},
        {'id': 2, 'nombre': 'Carlos Gómez', 'documento': '1000234567', 'telefono': '3109876543', 'correo': 'carlos@ejemplo.com'},
    ],
    'usuarios': [
        {'id': 1, 'usuario': 'admin', 'nombre': 'Administrador demo', 'rol': 'Administrador', 'activo': True, 'clave': 'admin123'},
        {'id': 2, 'usuario': 'vendedor', 'nombre': 'Vendedor demo', 'rol': 'Vendedor', 'activo': True, 'clave': 'ventas123'},
    ],
    'inventario': [], 'ventas': [], 'facturas': [], 'caja': [],
}


class DemoStore:
    def __init__(self):
        self.data = deepcopy(SEED)
        self.session_user = None
        self.cash_open_id = None

    def all(self, resource):
        return deepcopy(self.data[resource])

    def get(self, resource, ident):
        return next((deepcopy(x) for x in self.data[resource] if x['id'] == int(ident)), None)

    def create(self, resource, payload):
        data = deepcopy(payload)
        data['id'] = max((x['id'] for x in self.data[resource]), default=0) + 1
        self.data[resource].append(data)
        return deepcopy(data)

    def update(self, resource, ident, payload):
        for row in self.data[resource]:
            if row['id'] == int(ident):
                row.update(deepcopy(payload))
                return deepcopy(row)
        raise ValueError('No se encontró el registro.')

    def delete(self, resource, ident):
        before = len(self.data[resource])
        self.data[resource] = [x for x in self.data[resource] if x['id'] != int(ident)]
        if len(self.data[resource]) == before:
            raise ValueError('No se encontró el registro.')
        return True

    def login(self, usuario, clave):
        for user in self.data['usuarios']:
            if user['usuario'] == usuario and user['clave'] == clave and user['activo']:
                self.session_user = deepcopy(user)
                return {k: v for k, v in user.items() if k != 'clave'}
        raise ValueError('Usuario o contraseña incorrectos.')

    def stock_movement(self, product_id, kind, quantity, detail):
        product = self.get('productos', product_id)
        if not product:
            raise ValueError('Producto no encontrado.')
        old = int(product['stock'])
        if kind == 'Entrada':
            new = old + quantity
        elif kind == 'Salida':
            new = old - quantity
        else:  # ajuste: cantidad = existencia final
            new = quantity
        if new < 0:
            raise ValueError('No hay existencias suficientes.')
        self.update('productos', product_id, {'stock': new})
        return self.create('inventario', {'producto_id': product_id, 'producto': product['nombre'],
                                           'tipo': kind, 'cantidad': quantity, 'antes': old,
                                           'despues': new, 'detalle': detail, 'fecha': datetime.now().strftime('%Y-%m-%d %H:%M')})

    def register_sale(self, cart, client_id, method):
        if not self.cash_open_id:
            raise ValueError('Primero debes abrir la caja.')
        if not cart:
            raise ValueError('Agrega productos al carrito.')
        lines = []
        for pid, qty in cart.items():
            product = self.get('productos', pid)
            if not product or not product['activo'] or qty <= 0 or product['stock'] < qty:
                raise ValueError(f'Existencias insuficientes o producto inactivo: {pid}')
            lines.append({'producto_id': pid, 'producto': product['nombre'], 'cantidad': qty,
                          'precio': product['precio'], 'costo': product['costo'],
                          'subtotal': round(product['precio'] * qty, 2)})
        for line in lines:
            self.stock_movement(line['producto_id'], 'Salida', line['cantidad'], 'Venta')
        total = round(sum(x['subtotal'] for x in lines), 2)
        cost = round(sum(x['costo'] * x['cantidad'] for x in lines), 2)
        sale = self.create('ventas', {'fecha': datetime.now().strftime('%Y-%m-%d %H:%M'),
                                     'cliente_id': client_id, 'medio_pago': method, 'total': total,
                                     'costo': cost, 'lineas': lines, 'caja_id': self.cash_open_id})
        self.create('facturas', {'venta_id': sale['id'], 'numero': f"FAC-{sale['id']:05}",
                                'fecha': sale['fecha'], 'cliente_id': client_id, 'total': total,
                                'medio_pago': method, 'lineas': lines})
        return sale

    def open_cash(self, amount):
        if self.cash_open_id:
            raise ValueError('La caja ya está abierta.')
        row = self.create('caja', {'apertura': datetime.now().strftime('%Y-%m-%d %H:%M'),
                                   'monto_inicial': amount, 'estado': 'Abierta',
                                   'cierre': '', 'total_ventas': 0., 'monto_final': 0.})
        self.cash_open_id = row['id']
        return row

    def close_cash(self):
        if not self.cash_open_id:
            raise ValueError('No hay una caja abierta.')
        total = sum(x['total'] for x in self.data['ventas'] if x['caja_id'] == self.cash_open_id)
        cash = self.get('caja', self.cash_open_id)
        result = self.update('caja', self.cash_open_id, {'estado': 'Cerrada',
                              'cierre': datetime.now().strftime('%Y-%m-%d %H:%M'),
                              'total_ventas': total, 'monto_final': cash['monto_inicial'] + total})
        self.cash_open_id = None
        return result


store = DemoStore()
