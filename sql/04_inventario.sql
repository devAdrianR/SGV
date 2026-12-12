CREATE TABLE movimientos (
  id_movimiento NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  id_producto NUMBER NOT NULL REFERENCES productos,
  fecha DATE DEFAULT SYSDATE NOT NULL,
  tipo VARCHAR2(10) NOT NULL CHECK (tipo IN ('Entrada','Salida','Ajuste')),
  cantidad NUMBER NOT NULL CHECK (cantidad >= 0),
  stock_antes NUMBER NOT NULL,
  stock_despues NUMBER NOT NULL,
  detalle VARCHAR2(250)
);
CREATE OR REPLACE PACKAGE pkg_inventario AS
  PROCEDURE sp_listar(p_cursor OUT SYS_REFCURSOR);
  PROCEDURE sp_registrar(p_producto NUMBER, p_tipo VARCHAR2, p_cantidad NUMBER, p_detalle VARCHAR2);
END pkg_inventario;
/
CREATE OR REPLACE PACKAGE BODY pkg_inventario AS
  PROCEDURE sp_listar(p_cursor OUT SYS_REFCURSOR) IS
  BEGIN
    OPEN p_cursor FOR
      SELECT TO_CHAR(m.fecha, 'YYYY-MM-DD HH24:MI') AS fecha, p.nombre AS producto, m.tipo,
             m.cantidad, m.stock_antes AS antes, m.stock_despues AS despues, m.detalle
      FROM movimientos m JOIN productos p ON p.id_producto = m.id_producto
      ORDER BY m.id_movimiento;
  END;
  PROCEDURE sp_registrar(p_producto NUMBER, p_tipo VARCHAR2, p_cantidad NUMBER, p_detalle VARCHAR2) IS
    v_antes NUMBER;
    v_despues NUMBER;
  BEGIN
    IF p_cantidad IS NULL OR p_cantidad < 0 OR (p_cantidad = 0 AND p_tipo <> 'Ajuste') THEN
      RAISE_APPLICATION_ERROR(-20020, 'La cantidad no es válida.');
    END IF;
    SELECT stock INTO v_antes FROM productos
    WHERE id_producto = p_producto AND estado = 'A' FOR UPDATE;
    v_despues := CASE p_tipo WHEN 'Entrada' THEN v_antes + p_cantidad
                             WHEN 'Salida' THEN v_antes - p_cantidad
                             ELSE p_cantidad END;
    IF v_despues < 0 THEN
      RAISE_APPLICATION_ERROR(-20021, 'Stock insuficiente. Disponible: ' || v_antes);
    END IF;
    UPDATE productos SET stock = v_despues WHERE id_producto = p_producto;
    INSERT INTO movimientos (id_producto, tipo, cantidad, stock_antes, stock_despues, detalle)
    VALUES (p_producto, p_tipo, p_cantidad, v_antes, v_despues, p_detalle);
    COMMIT;
  EXCEPTION
    WHEN NO_DATA_FOUND THEN
      ROLLBACK;
      RAISE_APPLICATION_ERROR(-20022, 'El producto no existe o está inactivo.');
    WHEN OTHERS THEN
      ROLLBACK;
      RAISE;
  END;
END pkg_inventario;
/
SHOW ERRORS
EXIT