"""Transporte REST centralizado; se usa solo en modo API."""
import requests
from config import API_BASE_URL, API_TIMEOUT, ENDPOINTS


class APIError(Exception):
    pass


class APIClient:
    def __init__(self):
        self.token = None

    def request(self, method, resource, entity_id=None, payload=None, suffix=''):
        if resource not in ENDPOINTS:
            raise APIError(f'Recurso desconocido: {resource}')
        path = ENDPOINTS[resource]
        if entity_id is not None:
            path += '/' + str(entity_id)
        path += suffix
        headers = {'Authorization': f'Bearer {self.token}'} if self.token else {}
        try:
            result = requests.request(method, API_BASE_URL + path, json=payload,
                                      headers=headers, timeout=API_TIMEOUT)
            result.raise_for_status()
            if not result.content:
                return {}
            return result.json()
        except requests.RequestException as error:
            raise APIError(f'Error de comunicación con el backend: {error}') from error
        except ValueError as error:
            raise APIError('El backend respondió con datos que no son JSON.') from error


client = APIClient()
