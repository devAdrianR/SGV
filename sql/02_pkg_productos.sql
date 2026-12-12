CREATE OR REPLACE PACKAGE pkg_productos AS
  PROCEDURE sp_listar(p_cursor OUT SYS_REFCURSOR);
  PROCEDURE sp_insertar(p_codigo VARCHAR2, p_nombre VARCHAR2, p_desc VARCHAR2, p_categoria VARCHAR2,
    p_costo NUMBER, p_precio NUMBER, p_stock NUMBER, p_minimo NUMBER, p_estado VARCHAR2, p_id OUT NUMBER);
  PROCEDURE sp_actualizar(p_id NUMBER, p_codigo VARCHAR2, p_nombre VARCHAR2, p_desc VARCHAR2,
    p_categoria VARCHAR2, p_costo NUMBER, p_precio NUMBER, p_minimo NUMBER, p_estado VARCHAR2);
  PROCEDURE sp_eliminar(p_id NUMBER);
END pkg_productos;
/
CREATE OR REPLACE PACKAGE BODY pkg_productos AS
  FUNCTION fn_categoria(p_nombre VARCHAR2) RETURN NUMBER IS
    v_id NUMBER;
  BEGIN
    SELECT MIN(id_categoria) INTO v_id FROM categorias
    WHERE UPPER(nombre) = UPPER(NVL(TRIM(p_nombre), 'General'));
    IF v_id IS NULL THEN
      INSERT INTO categorias (nombre) VALUES (NVL(TRIM(p_nombre), 'General'))
      RETURNING id_categoria INTO v_id;
    END IF;
    RETURN v_id;
  END;
  PROCEDURE validar(p_costo NUMBER, p_precio NUMBER) IS
  BEGIN
    IF p_precio <= p_costo THEN
      RAISE_APPLICATION_ERROR(-20001, 'El precio de venta debe ser mayor al de compra.');
    END IF;
  END;
  PROCEDURE sp_listar(p_cursor OUT SYS_REFCURSOR) IS
  BEGIN
    OPEN p_cursor FOR
      SELECT p.id_producto AS id, p.codigo_producto AS codigo, p.nombre, p.descripcion,
             c.nombre AS categoria, p.precio_venta AS precio, p.precio_compra AS costo,
             p.stock, p.stock_minimo, p.estado
      FROM productos p JOIN categorias c ON c.id_categoria = p.id_categoria
      ORDER BY p.id_producto;
  END;
  PROCEDURE sp_insertar(p_codigo VARCHAR2, p_nombre VARCHAR2, p_desc VARCHAR2, p_categoria VARCHAR2,
    p_costo NUMBER, p_precio NUMBER, p_stock NUMBER, p_minimo NUMBER, p_estado VARCHAR2, p_id OUT NUMBER) IS
    v_cat NUMBER;
  BEGIN
    validar(p_costo, p_precio);
    v_cat := fn_categoria(p_categoria);
    INSERT INTO productos (codigo_producto, nombre, descripcion, precio_compra, precio_venta,
      stock, stock_minimo, id_categoria, estado)
    VALUES (p_codigo, p_nombre, p_desc, p_costo, p_precio, p_stock, p_minimo, v_cat, p_estado)
    RETURNING id_producto INTO p_id;
    COMMIT;
  EXCEPTION WHEN OTHERS THEN ROLLBACK; RAISE;
  END;
  PROCEDURE sp_actualizar(p_id NUMBER, p_codigo VARCHAR2, p_nombre VARCHAR2, p_desc VARCHAR2,
    p_categoria VARCHAR2, p_costo NUMBER, p_precio NUMBER, p_minimo NUMBER, p_estado VARCHAR2) IS
    v_cat NUMBER;
  BEGIN
    validar(p_costo, p_precio);
    v_cat := fn_categoria(p_categoria);
    UPDATE productos SET codigo_producto = p_codigo, nombre = p_nombre, descripcion = p_desc,
      precio_compra = p_costo, precio_venta = p_precio, stock_minimo = p_minimo,
      id_categoria = v_cat, estado = p_estado
    WHERE id_producto = p_id;
    IF SQL%ROWCOUNT = 0 THEN
      RAISE_APPLICATION_ERROR(-20002, 'El producto no existe.');
    END IF;
    COMMIT;
  EXCEPTION WHEN OTHERS THEN ROLLBACK; RAISE;
  END;
  PROCEDURE sp_eliminar(p_id NUMBER) IS
  BEGIN
    UPDATE productos SET estado = 'I' WHERE id_producto = p_id;
    IF SQL%ROWCOUNT = 0 THEN
      RAISE_APPLICATION_ERROR(-20002, 'El producto no existe.');
    END IF;
    COMMIT;
  END;
END pkg_productos;
/
SHOW ERRORS
EXIT