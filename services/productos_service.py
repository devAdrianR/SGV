"""Servicio de productos: llama a PKG_PRODUCTOS en Oracle."""
import oracledb
from services.db import conectar


def listar():
    with conectar() as conn, conn.cursor() as cur:
        ref = cur.var(oracledb.CURSOR)               # cursor de salida
        cur.callproc("pkg_productos.sp_listar", [ref])
        resultado = ref.getvalue()
        columnas = [c[0].lower() for c in resultado.description]
        filas = [dict(zip(columnas, f)) for f in resultado]
    for f in filas:
        f["activo"] = f.pop("estado") == "A"         # 'A'/'I' -> True/False
    return filas


def obtener(ident):
    for p in listar():
        if p["id"] == int(ident):
            return p
    raise ValueError("El producto no existe.")


def crear(d):
    with conectar() as conn, conn.cursor() as cur:
        nuevo = cur.var(int)                         # ID de salida
        cur.callproc("pkg_productos.sp_insertar", [
            d["codigo"], d["nombre"], d.get("descripcion"), d.get("categoria"),
            d["costo"], d["precio"], d.get("stock", 0), d.get("stock_minimo", 5),
            "A" if d.get("activo", True) else "I", nuevo])
        ident = nuevo.getvalue()
    return obtener(ident)


def actualizar(ident, cambios):
    d = {**obtener(ident), **cambios}                # actual + cambios
    with conectar() as conn, conn.cursor() as cur:
        cur.callproc("pkg_productos.sp_actualizar", [
            int(ident), d["codigo"], d["nombre"], d["descripcion"], d["categoria"],
            d["costo"], d["precio"], d["stock_minimo"], "A" if d["activo"] else "I"])
    return obtener(ident)


def eliminar(ident):
    with conectar() as conn, conn.cursor() as cur:
        cur.callproc("pkg_productos.sp_eliminar", [int(ident)])