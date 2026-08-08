import pytest
from django.urls import reverse

from citas.models import Cita


@pytest.mark.django_db
def test_ca04_confirmar_pendiente_pasa_a_confirmada(client, crear_cita):
    cita = crear_cita(estado=Cita.Estado.PENDIENTE)

    response = client.post(reverse("citas:confirmar", kwargs={"folio": cita.folio}))

    cita.refresh_from_db()
    assert response.status_code == 302
    assert cita.estado == Cita.Estado.CONFIRMADA


@pytest.mark.django_db
def test_ca05_atender_confirmada_pasa_a_atendida(client, crear_cita):
    cita = crear_cita(estado=Cita.Estado.CONFIRMADA)

    client.post(reverse("citas:atender", kwargs={"folio": cita.folio}))

    cita.refresh_from_db()
    assert cita.estado == Cita.Estado.ATENDIDA


@pytest.mark.django_db
@pytest.mark.parametrize("estado_inicial", [Cita.Estado.PENDIENTE, Cita.Estado.CONFIRMADA])
def test_ca06_cancelar_desde_pendiente_o_confirmada(client, crear_cita, estado_inicial):
    cita = crear_cita(estado=estado_inicial)

    client.post(reverse("citas:cancelar", kwargs={"folio": cita.folio}))

    cita.refresh_from_db()
    assert cita.estado == Cita.Estado.CANCELADA


@pytest.mark.django_db
def test_ca07_cancelar_una_cita_atendida_se_rechaza(client, crear_cita):
    cita = crear_cita(estado=Cita.Estado.ATENDIDA)

    response = client.post(reverse("citas:cancelar", kwargs={"folio": cita.folio}))

    cita.refresh_from_db()
    assert response.status_code == 302  # redirige al detalle con mensaje de error
    assert cita.estado == Cita.Estado.ATENDIDA  # el estado NO cambió


@pytest.mark.django_db
def test_ca11_eliminar_cita_la_quita_de_la_lista(client, crear_cita):
    cita = crear_cita()
    folio = cita.folio

    response = client.post(reverse("citas:eliminar", kwargs={"folio": folio}))

    assert response.status_code == 302
    assert not Cita.objects.filter(folio=folio).exists()

    lista = client.get(reverse("citas:lista"))
    # No debe quedar ninguna fila de la tabla para el folio eliminado (el
    # folio SÍ puede aparecer aparte en el mensaje flash de confirmación).
    assert folio not in [c.folio for c in lista.context["citas"]]
