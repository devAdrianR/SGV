from services.db import conectar      # tu función de conexión

with conectar() as conn:              # abre la conexión
    with conn.cursor() as cur:        # el cursor ejecuta consultas
        cur.execute("SELECT nombre, precio_venta, stock FROM productos")
        for fila in cur:              # recorre cada producto
            print(fila)               # lo muestra en la terminalpython probar_datos.py