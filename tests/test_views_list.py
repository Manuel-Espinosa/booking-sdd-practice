import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_ca08_lista_muestra_folio_paciente_fecha_hora_y_estado(client, crear_cita, hora_base):
    cita = crear_cita(fecha_hora=hora_base, paciente="Roberto Diaz")

    response = client.get(reverse("citas:lista"))

    assert response.status_code == 200
    content = response.content.decode()
    assert cita.folio in content
    assert "Roberto Diaz" in content
    assert "Pendiente" in content


@pytest.mark.django_db
def test_lista_vacia_no_falla(client):
    response = client.get(reverse("citas:lista"))
    assert response.status_code == 200
    assert response.context["citas"].count() == 0
