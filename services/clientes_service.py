"""Servicio de clientes: llama a PKG_CLIENTES en Oracle."""
import oracledb
from services.db import conectar

CAMPOS = ("nombre", "documento", "telefono", "correo", "direccion")


def listar():
    with conectar() as conn, conn.cursor() as cur:
        ref = cur.var(oracledb.CURSOR)
        cur.callproc("pkg_clientes.sp_listar", [ref])
        res = ref.getvalue()
        cols = [c[0].lower() for c in res.description]
        # los NULL se muestran como texto vacío
        return [{k: "" if v is None else v for k, v in zip(cols, f)} for f in res]


def obtener(ident):
    for c in listar():
        if c["id"] == int(ident):
            return c
    raise ValueError("El cliente no existe.")


def crear(d):
    with conectar() as conn, conn.cursor() as cur:
        nuevo = cur.var(int)
        cur.callproc("pkg_clientes.sp_insertar", [d.get(k) for k in CAMPOS] + [nuevo])
        ident = nuevo.getvalue()
    return obtener(ident)


def actualizar(ident, cambios):
    d = {**obtener(ident), **cambios}
    with conectar() as conn, conn.cursor() as cur:
        cur.callproc("pkg_clientes.sp_actualizar", [int(ident)] + [d.get(k) for k in CAMPOS])
    return obtener(ident)


def eliminar(ident):
    with conectar() as conn, conn.cursor() as cur:
        cur.callproc("pkg_clientes.sp_eliminar", [int(ident)])