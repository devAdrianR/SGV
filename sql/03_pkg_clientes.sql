CREATE OR REPLACE PACKAGE pkg_clientes AS
  PROCEDURE sp_listar(p_cursor OUT SYS_REFCURSOR);
  PROCEDURE sp_insertar(p_nombre VARCHAR2, p_documento VARCHAR2, p_telefono VARCHAR2,
    p_email VARCHAR2, p_direccion VARCHAR2, p_id OUT NUMBER);
  PROCEDURE sp_actualizar(p_id NUMBER, p_nombre VARCHAR2, p_documento VARCHAR2,
    p_telefono VARCHAR2, p_email VARCHAR2, p_direccion VARCHAR2);
  PROCEDURE sp_eliminar(p_id NUMBER);
END pkg_clientes;
/
CREATE OR REPLACE PACKAGE BODY pkg_clientes AS
  PROCEDURE proteger(p_id NUMBER) IS
    v_total NUMBER;
  BEGIN
    SELECT COUNT(*) INTO v_total FROM clientes WHERE id_cliente = p_id AND documento = '0';
    IF v_total > 0 THEN
      RAISE_APPLICATION_ERROR(-20010, 'Consumidor Final no se puede modificar ni eliminar.');
    END IF;
  END;
  PROCEDURE sp_listar(p_cursor OUT SYS_REFCURSOR) IS
  BEGIN
    OPEN p_cursor FOR
      SELECT id_cliente AS id, nombre, documento, telefono, email AS correo, direccion
      FROM clientes ORDER BY id_cliente;
  END;
  PROCEDURE sp_insertar(p_nombre VARCHAR2, p_documento VARCHAR2, p_telefono VARCHAR2,
    p_email VARCHAR2, p_direccion VARCHAR2, p_id OUT NUMBER) IS
  BEGIN
    INSERT INTO clientes (nombre, documento, telefono, email, direccion)
    VALUES (TRIM(p_nombre), TRIM(p_documento), p_telefono, p_email, p_direccion)
    RETURNING id_cliente INTO p_id;
    COMMIT;
  EXCEPTION WHEN DUP_VAL_ON_INDEX THEN
    ROLLBACK;
    RAISE_APPLICATION_ERROR(-20011, 'Ya existe un cliente con ese documento.');
  END;
  PROCEDURE sp_actualizar(p_id NUMBER, p_nombre VARCHAR2, p_documento VARCHAR2,
    p_telefono VARCHAR2, p_email VARCHAR2, p_direccion VARCHAR2) IS
  BEGIN
    proteger(p_id);
    UPDATE clientes SET nombre = TRIM(p_nombre), documento = TRIM(p_documento),
      telefono = p_telefono, email = p_email, direccion = p_direccion
    WHERE id_cliente = p_id;
    COMMIT;
  EXCEPTION WHEN DUP_VAL_ON_INDEX THEN
    ROLLBACK;
    RAISE_APPLICATION_ERROR(-20011, 'Ya existe un cliente con ese documento.');
  END;
  PROCEDURE sp_eliminar(p_id NUMBER) IS
  BEGIN
    proteger(p_id);
    DELETE FROM clientes WHERE id_cliente = p_id;
    COMMIT;
  END;
END pkg_clientes;
/
SHOW ERRORS
EXIT