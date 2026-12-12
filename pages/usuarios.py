from components.crud import CrudPage


def build(page, refresh):
    return CrudPage(page, refresh, 'usuarios', 'Usuarios',
        [('usuario', 'Nombre de usuario', 'text'), ('nombre', 'Nombre completo', 'text'),
         ('clave', 'Contraseña (vacío = conservar al editar)', 'password'),
         ('rol', 'Rol', 'choice:Administrador,Vendedor,Cajero'), ('activo', 'Activo', 'boolean')],
        [('id', 'ID'), ('usuario', 'Usuario'), ('nombre', 'Nombre'), ('rol', 'Rol'), ('activo', 'Activo')],
        'Usuarios, perfiles y accesos', {'activo': lambda x: 'Sí' if x else 'No'},
        state_field='activo').render()
