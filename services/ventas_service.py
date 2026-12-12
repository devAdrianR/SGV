"""Servicio de ventas y facturas: llama a PKG_VENTAS y PKG_FACTURAS."""
import json
import oracledb
from services.db import conectar


def _leer(cur, procedimiento):
    ref = cur.var(oracledb.CURSOR)
    cur.callproc(procedimiento, [ref])
    res = ref.getvalue()
    cols = [c[0].lower() for c in res.description]
    return [dict(zip(cols, f)) for f in res]


def registrar(cart, cliente_id, metodo):
    items = json.dumps([{'id': p, 'cantidad': q} for p, q in cart.items()])
    with conectar() as conn, conn.cursor() as cur:
        nuevo = cur.var(int)
        cur.callproc('pkg_ventas.sp_registrar', [cliente_id, metodo, items, nuevo])
        return {'id': nuevo.getvalue()}


def listar():
    with conectar() as conn, conn.cursor() as cur:
        return _leer(cur, 'pkg_facturas.sp_listar')


def facturas():
    with conectar() as conn, conn.cursor() as cur:
        ventas = _leer(cur, 'pkg_facturas.sp_listar')
        lineas = _leer(cur, 'pkg_facturas.sp_lineas')
    for v in ventas:                                     # une cada factura con sus productos
        v['lineas'] = [l for l in lineas if l['id_venta'] == v['id']]
    return ventas