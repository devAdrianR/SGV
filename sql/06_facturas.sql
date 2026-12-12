CREATE OR REPLACE PACKAGE pkg_facturas AS
  PROCEDURE sp_listar(p_cursor OUT SYS_REFCURSOR);
  PROCEDURE sp_lineas(p_cursor OUT SYS_REFCURSOR);
END pkg_facturas;
/
CREATE OR REPLACE PACKAGE BODY pkg_facturas AS
  PROCEDURE sp_listar(p_cursor OUT SYS_REFCURSOR) IS
  BEGIN
    OPEN p_cursor FOR
      SELECT v.id_venta AS id, v.numero_factura AS numero,
             TO_CHAR(v.fecha, 'YYYY-MM-DD HH24:MI') AS fecha,
             v.id_cliente AS cliente_id, c.nombre AS cliente,
             v.subtotal, v.impuestos, v.total, v.metodo_pago AS medio_pago, v.estado,
             NVL((SELECT SUM(d.cantidad * p.precio_compra)
                  FROM detalle_venta d JOIN productos p ON p.id_producto = d.id_producto
                  WHERE d.id_venta = v.id_venta), 0) AS costo
      FROM ventas v JOIN clientes c ON c.id_cliente = v.id_cliente
      ORDER BY v.id_venta;
  END;
  PROCEDURE sp_lineas(p_cursor OUT SYS_REFCURSOR) IS
  BEGIN
    OPEN p_cursor FOR
      SELECT d.id_venta, p.nombre AS producto, d.cantidad, d.subtotal
      FROM detalle_venta d JOIN productos p ON p.id_producto = d.id_producto
      ORDER BY d.id_detalle;
  END;
END pkg_facturas;
/
SHOW ERRORS
EXIT