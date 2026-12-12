"""Servicio de inventario: llama a PKG_INVENTARIO."""
import oracledb
from services.db import conectar


def listar():
    with conectar() as conn, conn.cursor() as cur:
        ref = cur.var(oracledb.CURSOR)
        cur.callproc("pkg_inventario.sp_listar", [ref])
        res = ref.getvalue()
        cols = [c[0].lower() for c in res.description]
        return [dict(zip(cols, f)) for f in res]


def registrar(producto_id, tipo, cantidad, detalle):
    with conectar() as conn, conn.cursor() as cur:
        cur.callproc("pkg_inventario.sp_registrar",
                     [producto_id, tipo, cantidad, detalle])