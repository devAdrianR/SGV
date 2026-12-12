from components.crud import CrudPage
from components.ui import money


def build(page, refresh):
    return CrudPage(page, refresh, 'productos', 'Productos',
        # Campos del formulario: (clave, etiqueta, tipo)
        [('codigo', 'Código', 'text'), ('nombre', 'Nombre', 'text'),
         ('descripcion', 'Descripción', 'text'), ('categoria', 'Categoría', 'text'),
         ('precio', 'Precio de venta', 'float'), ('costo', 'Costo unitario', 'float'),
         ('stock', 'Existencias iniciales', 'int'), ('stock_minimo', 'Stock mínimo', 'int'),
         ('activo', 'Activo', 'boolean')],
        # Columnas de la tabla: (clave, encabezado)
        [('id', 'ID'), ('codigo', 'Código'), ('nombre', 'Producto'),
         ('categoria', 'Categoría'), ('precio', 'Precio'), ('stock', 'Stock'),
         ('stock_minimo', 'Mínimo'), ('activo', 'Activo')],
        'Catálogo, precios y disponibilidad',
        {'precio': money, 'activo': lambda x: 'Sí' if x else 'No'},
        state_field='activo').render()