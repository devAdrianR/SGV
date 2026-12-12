"""Autenticación; el backend real debe verificar credenciales y permisos."""
from services.repository import repo


def iniciar_sesion(usuario, clave):
    return repo.login(usuario, clave)
