CREATE TABLE ventas (
  id_venta NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  numero_factura VARCHAR2(20) UNIQUE,
  fecha DATE DEFAULT SYSDATE NOT NULL,
  id_cliente NUMBER NOT NULL REFERENCES clientes,
  subtotal NUMBER(14,2) NOT NULL,
  impuestos NUMBER(14,2) NOT NULL,
  total NUMBER(14,2) NOT NULL,
  metodo_pago VARCHAR2(20) NOT NULL CHECK (metodo_pago IN ('Efectivo','Tarjeta','Transferencia','Mixto')),
  estado VARCHAR2(10) DEFAULT 'Emitida' NOT NULL CHECK (estado IN ('Emitida','Anulada'))
);
CREATE TABLE detalle_venta (
  id_detalle NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  id_venta NUMBER NOT NULL REFERENCES ventas,
  id_producto NUMBER NOT NULL REFERENCES productos,
  cantidad NUMBER NOT NULL CHECK (cantidad > 0),
  precio_unitario NUMBER(12,2) NOT NULL,
  subtotal NUMBER(14,2) NOT NULL
);
CREATE OR REPLACE PACKAGE pkg_ventas AS
  PROCEDURE sp_registrar(p_cliente NUMBER, p_metodo VARCHAR2, p_items VARCHAR2, p_id OUT NUMBER);
  PROCEDURE sp_listar(p_cursor OUT SYS_REFCURSOR);
END pkg_ventas;
/
CREATE OR REPLACE PACKAGE BODY pkg_ventas AS
  PROCEDURE sp_registrar(p_cliente NUMBER, p_metodo VARCHAR2, p_items VARCHAR2, p_id OUT NUMBER) IS
    v_cli NUMBER;
    v_nombre productos.nombre%TYPE;
    v_stock NUMBER;
    v_precio NUMBER;
    v_total NUMBER := 0;
    v_imp NUMBER;
  BEGIN
    IF p_items IS NULL OR p_items = '[]' THEN
      RAISE_APPLICATION_ERROR(-20030, 'El carrito está vacío.');
    END IF;
    v_cli := NVL(NULLIF(p_cliente, 0), 0);
    IF v_cli = 0 THEN
      SELECT id_cliente INTO v_cli FROM clientes WHERE documento = '0';
    END IF;
    INSERT INTO ventas (id_cliente, metodo_pago, subtotal, impuestos, total)
    VALUES (v_cli, p_metodo, 0, 0, 0) RETURNING id_venta INTO p_id;
    FOR it IN (SELECT id, cantidad FROM JSON_TABLE(p_items, '$[*]'
               COLUMNS (id NUMBER PATH '$.id', cantidad NUMBER PATH '$.cantidad'))) LOOP
      IF it.cantidad IS NULL OR it.cantidad <= 0 THEN
        RAISE_APPLICATION_ERROR(-20033, 'Cantidad inválida en el carrito.');
      END IF;
      BEGIN
        SELECT nombre, stock, precio_venta INTO v_nombre, v_stock, v_precio
        FROM productos WHERE id_producto = it.id AND estado = 'A' FOR UPDATE;
      EXCEPTION WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(-20031, 'El producto ' || it.id || ' no existe o está inactivo.');
      END;
      IF v_stock < it.cantidad THEN
        RAISE_APPLICATION_ERROR(-20032, 'Stock insuficiente de ' || v_nombre || '. Disponible: ' || v_stock);
      END IF;
      INSERT INTO detalle_venta (id_venta, id_producto, cantidad, precio_unitario, subtotal)
      VALUES (p_id, it.id, it.cantidad, v_precio, v_precio * it.cantidad);
      UPDATE productos SET stock = stock - it.cantidad WHERE id_producto = it.id;
      INSERT INTO movimientos (id_producto, tipo, cantidad, stock_antes, stock_despues, detalle)
      VALUES (it.id, 'Salida', it.cantidad, v_stock, v_stock - it.cantidad, 'Venta #' || p_id);
      v_total := v_total + v_precio * it.cantidad;
    END LOOP;
    v_imp := ROUND(v_total - v_total / 1.19, 2);
    UPDATE ventas SET subtotal = v_total - v_imp, impuestos = v_imp, total = v_total,
      numero_factura = 'F-' || LPAD(p_id, 6, '0')
    WHERE id_venta = p_id;
    COMMIT;
  EXCEPTION WHEN OTHERS THEN ROLLBACK; RAISE;
  END;
  PROCEDURE sp_listar(p_cursor OUT SYS_REFCURSOR) IS
  BEGIN
    OPEN p_cursor FOR
      SELECT v.id_venta AS id, v.numero_factura AS factura, TO_CHAR(v.fecha, 'YYYY-MM-DD HH24:MI') AS fecha,
             v.id_cliente AS cliente_id, c.nombre AS cliente, v.subtotal, v.impuestos, v.total,
             v.metodo_pago, v.estado
      FROM ventas v JOIN clientes c ON c.id_cliente = v.id_cliente
      ORDER BY v.id_venta;
  END;
END pkg_ventas;
/
SHOW ERRORS
EXIT