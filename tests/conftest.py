import datetime

import pytest
from django.utils import timezone

from citas.models import Cita


@pytest.fixture
def hora_base():
    """Fecha/hora de referencia (con timezone) para construir Citas en pruebas."""
    return timezone.make_aware(datetime.datetime(2026, 9, 1, 10, 0))


@pytest.fixture
def crear_cita(db):
    """Factory para crear Citas válidas en pruebas, pasando por full_clean()."""

    def _crear(**overrides):
        defaults = {
            "paciente": "Paciente de Prueba",
            "telefono": "7710000000",
            "fecha_hora": timezone.make_aware(datetime.datetime(2026, 9, 1, 10, 0)),
            "motivo": "Consulta general",
        }
        defaults.update(overrides)
        cita = Cita(**defaults)
        cita.full_clean()
        cita.save()
        return cita

    return _crear
