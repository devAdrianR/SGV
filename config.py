"""Configuración externa. No conecta directamente con Oracle."""
import os


def load_env(path='.env'):
    if not os.path.isfile(path):
        return
    with open(path, encoding='utf-8') as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith('#') or '=' not in line:
                continue
            key, val = line.split('=', 1)
            os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


load_env()
API_BASE_URL = os.getenv('SGV_API_URL', 'http://127.0.0.1:8000').rstrip('/')
DATA_MODE = os.getenv('SGV_DATA_MODE', 'demo').lower()
API_TIMEOUT = int(os.getenv('SGV_API_TIMEOUT', '10'))
# Los endpoints son contratos PROPUESTOS, no afirmaciones sobre un backend real.
ENDPOINTS = {
    'auth': '/auth/login', 'productos': '/productos', 'clientes': '/clientes',
    'inventario': '/inventario/movimientos', 'ventas': '/ventas',
    'facturas': '/facturas', 'caja': '/caja', 'usuarios': '/usuarios',
    'reportes': '/reportes',
}
