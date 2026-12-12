# SGV — Sistema de Gestión de Ventas

Aplicación de escritorio académica desarrollada **exclusivamente con Python y Flet**. Su interfaz trabaja con datos temporales de demostración o se conecta a un backend REST externo usando `requests`. **No crea ni modifica una base de datos Oracle**.

## Requisitos

- Windows 10/11, macOS o Linux con entorno gráfico.
- Python 3.11 o superior recomendado.
- Conexión a internet para instalar dependencias la primera vez.
- Visual Studio Code (opcional).

## Instalación rápida (Windows / PowerShell)

1. Descomprimir el ZIP y abrir la carpeta **SGV** en Visual Studio Code.
2. Abrir **Terminal > Nueva terminal** y ejecutar:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Si PowerShell bloquea la activación, se puede omitir y usar directamente:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Para macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

También es posible ejecutar `flet run main.py` si está disponible el CLI de Flet. Consultar documentación oficial: https://flet.dev/docs/getting-started/running-app/.

## Ingresar al modo demostración

- **Usuario:** `admin`
- **Contraseña:** `admin123`
- También: `vendedor` / `ventas123`.
- Inicialmente hay cinco productos, dos clientes y dos usuarios.
- **Los cambios viven en memoria**: se pierden al cerrar la aplicación. No contiene persistencia ni credenciales aptas para producción.
- Para efectuar una venta, **abre primero la caja**, agrega productos al carrito, elige cliente y método de pago y confirma.

## Funciones por módulo

| Módulo | Funciones demostración | Integración pendiente |
| --- | --- | --- |
| Login | Verifica usuario/contraseña demo | Autenticación y JWT reales |
| Dashboard | Totales, ganancia bruta aproximada, alertas, últimas ventas | Agregaciones del backend |
| Productos | Alta, consulta, búsqueda, edición, activación/desactivación | CRUD productos |
| Clientes | Alta, consulta, búsqueda, edición, eliminación, historial | CRUD clientes y ventas |
| Inventario | Entradas, salidas, ajustes, historial | Movimientos y transacciones |
| Punto de venta | Búsqueda, carrito, cambio de cantidades, pago y venta | Venta transaccional y stock |
| Facturación | Lista, detalle y comprobante de impresión HTML | Facturación y documentos legales |
| Caja | Apertura, cierre e historial | Control de sesiones de caja |
| Reportes | Ventas diarias/mensuales, top productos, existencias, margen bruto, CSV | Reportes consolidados del backend |
| Usuarios | Crear, editar, consultar, activar/desactivar, asignar rol | Usuarios, roles, políticas de acceso |

**Importante:** los comprobantes de impresión demo **no constituyen facturas electrónicas** ni cumplen requisitos tributarios. La función abre el comprobante HTML en el navegador predeterminado y allí se puede imprimir. Los reportes CSV se guardan en `Documentos/SGV_reportes` del sistema. No se usa una librería gráfica adicional para las barras: son controles Flet.

## Configurar el modo API

1. Copiar `.env.example` a `.env`.
2. Editar las variables:

```dotenv
SGV_DATA_MODE=api
SGV_API_URL=http://127.0.0.1:8000
SGV_API_TIMEOUT=10
```

3. Verificar que el backend **ya exista, esté disponible** y que sus endpoints y contratos coincidan. Este proyecto NO presupone que estén implementados.
4. Las rutas se concentran en `config.py` (`ENDPOINTS`). Ajustarlas según el backend real.
5. El transporte HTTP y token se administran desde `services/api.py`. La interfaz **no ejecuta SQL ni se conecta a Oracle directamente**. La conexión Oracle corresponde exclusivamente al backend existente.

### Contratos de API propuestos (NO implementados)

La siguiente tabla es una **guía de integración**, NO una descripción de endpoints confirmados. El frontend no crea estos endpoints:

| Recurso | Método y ruta PROPUESTOS | Entrada/salida esperada |
| --- | --- | --- |
| Acceso | `POST /auth/login` | `{usuario, contrasena}` → `{access_token, usuario:{...}}` |
| Productos | `GET /productos`, `GET /productos/{id}`, `POST /productos`, `PUT /productos/{id}`, `DELETE /productos/{id}` | Producto con `id,nombre,categoria,precio,costo,stock,activo` |
| Clientes | CRUD `/clientes[/{id}]` | `id,nombre,documento,telefono,correo` |
| Inventario | `GET/POST /inventario/movimientos` | `producto_id,tipo,cantidad,detalle` y fecha/stock resultante |
| Ventas | `GET/POST /ventas` | `items:[{producto_id,cantidad}],cliente_id,medio_pago`; respuesta con total/id |
| Facturas | `GET /facturas` | `numero,fecha,cliente_id,medio_pago,total,lineas` |
| Caja | `GET /caja`, `POST /caja/apertura`, `POST /caja/cierre` | Apertura `{monto_inicial}`; cierre registrado por servidor |
| Usuarios | CRUD `/usuarios[/{id}]` | `id,usuario,nombre,rol,activo` (+ contraseña solo para guardar) |
| Reportes | `GET /reportes` (reservado) | Opcional: el cliente calcula reportes con las ventas/stock recibidos |

Para listas se acepta JSON `[...]`, `{ "items": [...] }` o `{ "data": [...] }`. Conviene alinear el resto de los formatos de respuesta antes de activar el modo API.

**Puntos que deben resolverse en el backend:** inicio de sesión seguro, permisos por rol, protección de credenciales, stock transaccional, comprobación de caja abierta, consecutivos reales de facturas, impuestos, anulaciones, arqueos y concurrencia. El modo demo ilustra flujos, pero **no reemplaza esas garantías**. Los roles en este frontend son solo categorías visuales; los permisos reales deben aplicarse en el servidor.

## Estructura

```text
SGV/
  main.py                  # Punto de entrada y navegación
  config.py                # Variables de entorno y rutas propuestas
  .env.example             # Plantilla de configuración
  requirements.txt         # Dependencias mínimas
  README.md
  assets/                  # Reservado para recursos visuales
  components/
    ui.py                  # Controles, tablas, avisos, formularios
    crud.py                # CRUD genérico
  pages/
    login.py dashboard.py productos.py clientes.py inventario.py
    ventas.py facturacion.py caja.py reportes.py usuarios.py
  services/
    api.py                 # requests y errores HTTP
    demo.py                # Datos en memoria y lógica demo
    repository.py          # Selector demo/API
    auth_service.py productos_service.py clientes_service.py
    inventario_service.py ventas_service.py
  models/
    producto.py cliente.py usuario.py
  tests/
    test_demo.py
```

## Comprobación rápida

```bash
python -m compileall -q .
python -m unittest discover -s tests -v
```

Estas pruebas comprueban lógica de demostración sin conectar a ninguna base de datos. Para comprobar el **renderizado real**, debe instalarse Flet y ejecutar la aplicación en un ordenador con entorno gráfico.

## Limitaciones conocidas

- Los datos demo no se guardan al salir.
- Se muestra el historial de compras del cliente por identificador.
- El cambio de existencias desde edición directa de producto no genera un movimiento; para trazabilidad usar el módulo Inventario.
- El reporte de ganancias muestra **margen bruto estimado** (ventas menos costo de unidades), no utilidad neta contable.
- La exportación de facturas es un comprobante HTML imprimible, no un PDF fiscal.
- El frontend en modo API requiere adaptar las rutas reales y validar los esquemas en cuanto se disponga del contrato del backend.

Creado para facilitar la explicación de un parcial universitario: separación clara de interfaz, servicios y modelos.
