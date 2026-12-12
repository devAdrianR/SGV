
from config import DATA_MODE
from services.demo import store
from services.api import client
from services import productos_service, clientes_service, inventario_service, ventas_service

ORACLE = {'productos': productos_service, 'clientes': clientes_service,
          'inventario': inventario_service, 'ventas': ventas_service}

class Repository:
    def __init__(self, mode=DATA_MODE):
        self.mode = mode

    @property
    def is_demo(self):
        return self.mode == 'demo'

    def all(self, kind):
        if kind == 'facturas':
            return ventas_service.facturas()
        if kind in ORACLE:
            return ORACLE[kind].listar()
        result = store.all(kind) if self.is_demo else client.request('GET', kind)
        if isinstance(result, dict):
            result = result.get('items', result.get('data', []))
        if not isinstance(result, list):
            raise ValueError('Respuesta API inesperada: se esperaba una lista.')
        return result

    def get(self, kind, ident):
        if kind in ORACLE:
            return ORACLE[kind].obtener(ident)
        return store.get(kind, ident) if self.is_demo else client.request('GET', kind, ident)

    def create(self, kind, data):
        if kind in ORACLE:
            return ORACLE[kind].crear(data)
        return store.create(kind, data) if self.is_demo else client.request('POST', kind, payload=data)

    def update(self, kind, ident, data):
        if kind in ORACLE:
            return ORACLE[kind].actualizar(ident, data)
        return store.update(kind, ident, data) if self.is_demo else client.request('PUT', kind, ident, data)

    def delete(self, kind, ident):
        if kind in ORACLE:
            return ORACLE[kind].eliminar(ident)
        return store.delete(kind, ident) if self.is_demo else client.request('DELETE', kind, ident)

    def login(self, username, password):
        if self.is_demo:
            return store.login(username, password)
        response = client.request('POST', 'auth', payload={'usuario': username, 'contrasena': password})
        client.token = response.get('access_token')
        return response.get('usuario', response)

    def inventory(self, pid, kind, quantity, detail):
        return inventario_service.registrar(pid, kind, quantity, detail)

    def sell(self, cart, cid, method):
        return ventas_service.registrar(cart, cid, method)

    def cash_open(self, amount):
        if self.is_demo:
            return store.open_cash(amount)
        return client.request('POST', 'caja', payload={'monto_inicial': amount}, suffix='/apertura')

    def cash_close(self):
        if self.is_demo:
            return store.close_cash()
        return client.request('POST', 'caja', suffix='/cierre')


repo = Repository()
