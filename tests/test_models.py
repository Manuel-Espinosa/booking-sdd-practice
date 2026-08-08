import datetime

import pytest
from django.core.exceptions import ValidationError
from django.utils import timezone

from citas.models import Cita


@pytest.mark.django_db
def test_ca01_registro_valido_asigna_folio_y_estado_pendiente(crear_cita):
    cita = crear_cita()

    assert cita.folio  # se autogeneró (RN-003)
    assert cita.folio.startswith("C-")
    assert cita.estado == Cita.Estado.PENDIENTE  # FR-003


@pytest.mark.django_db
def test_rn003_folio_es_unico_entre_varias_citas(crear_cita, hora_base):
    c1 = crear_cita(fecha_hora=hora_base)
    c2 = crear_cita(fecha_hora=hora_base + datetime.timedelta(hours=1))

    assert c1.folio != c2.folio


@pytest.mark.django_db
def test_ca02_rechaza_traslape_de_horario_al_crear(crear_cita, hora_base):
    crear_cita(fecha_hora=hora_base)  # Cita activa (Pendiente) ya ocupa ese horario

    duplicada = Cita(
        paciente="Otro Paciente",
        telefono="7712223333",
        fecha_hora=hora_base,
        motivo="Otra consulta",
    )

    with pytest.raises(ValidationError):
        duplicada.full_clean()


@pytest.mark.django_db
def test_ca03_permite_horario_de_cita_cancelada(crear_cita, hora_base):
    cancelada = crear_cita(fecha_hora=hora_base, estado=Cita.Estado.CANCELADA)

    nueva = Cita(
        paciente="Paciente Nuevo",
        telefono="7714445555",
        fecha_hora=hora_base,
        motivo="Consulta de seguimiento",
    )
    nueva.full_clean()  # no debe lanzar ValidationError
    nueva.save()

    assert nueva.pk != cancelada.pk
    assert Cita.objects.filter(fecha_hora=hora_base).count() == 2


@pytest.mark.django_db
def test_editar_una_cita_sin_cambiar_su_fecha_no_se_autorrechaza(crear_cita, hora_base):
    cita = crear_cita(fecha_hora=hora_base)

    cita.motivo = "Motivo actualizado"
    cita.full_clean()  # no debe lanzar ValidationError al no traslaparse consigo misma
    cita.save()

    cita.refresh_from_db()
    assert cita.motivo == "Motivo actualizado"


@pytest.mark.django_db
def test_rn002_transiciones_validas_del_ciclo_de_vida(crear_cita):
    cita = crear_cita()

    assert cita.puede_transicionar_a(Cita.Estado.CONFIRMADA) is True
    assert cita.puede_transicionar_a(Cita.Estado.ATENDIDA) is False
    assert cita.puede_transicionar_a(Cita.Estado.CANCELADA) is True

    cita.estado = Cita.Estado.CONFIRMADA
    assert cita.puede_transicionar_a(Cita.Estado.ATENDIDA) is True
    assert cita.puede_transicionar_a(Cita.Estado.CANCELADA) is True

    cita.estado = Cita.Estado.ATENDIDA
    assert cita.puede_transicionar_a(Cita.Estado.CANCELADA) is False
    assert cita.puede_transicionar_a(Cita.Estado.CONFIRMADA) is False
