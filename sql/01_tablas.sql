CREATE TABLE categorias (
  id_categoria NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nombre VARCHAR2(60) NOT NULL UNIQUE
);
CREATE TABLE productos (
  id_producto NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  codigo_producto VARCHAR2(30) NOT NULL UNIQUE,
  nombre VARCHAR2(100) NOT NULL,
  descripcion VARCHAR2(250),
  precio_compra NUMBER(12,2) NOT NULL,
  precio_venta NUMBER(12,2) NOT NULL,
  stock NUMBER DEFAULT 0 NOT NULL CHECK (stock >= 0),
  stock_minimo NUMBER DEFAULT 5 NOT NULL,
  id_categoria NUMBER NOT NULL REFERENCES categorias,
  estado CHAR(1) DEFAULT 'A' NOT NULL CHECK (estado IN ('A','I')),
  CHECK (precio_venta > precio_compra)
);
CREATE TABLE clientes (
  id_cliente NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  nombre VARCHAR2(100) NOT NULL,
  documento VARCHAR2(30) NOT NULL UNIQUE,
  telefono VARCHAR2(30),
  email VARCHAR2(100),
  direccion VARCHAR2(150),
  fecha_registro DATE DEFAULT SYSDATE NOT NULL
);
INSERT INTO categorias (nombre) VALUES ('General');
INSERT INTO productos (codigo_producto, nombre, precio_compra, precio_venta, stock, id_categoria)
VALUES ('P001', 'Café molido 500 g', 13000, 18500, 36, 1);
INSERT INTO productos (codigo_producto, nombre, precio_compra, precio_venta, stock, id_categoria)
VALUES ('P002', 'Arroz 1 kg', 4500, 6200, 80, 1);
INSERT INTO clientes (nombre, documento) VALUES ('Consumidor Final', '0');
COMMIT;
EXIT