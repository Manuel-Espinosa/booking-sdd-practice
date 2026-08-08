import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_fr005_detalle_muestra_todos_los_campos(client, crear_cita, hora_base):
    cita = crear_cita(
        fecha_hora=hora_base,
        paciente="Sofia Ruiz",
        telefono="7718887777",
        motivo="Chequeo",
        notas="Alergica a la penicilina",
    )

    response = client.get(reverse("citas:detalle", kwargs={"folio": cita.folio}))

    assert response.status_code == 200
    content = response.content.decode()
    assert "Sofia Ruiz" in content
    assert "7718887777" in content
    assert "Chequeo" in content
    assert "Alergica a la penicilina" in content


@pytest.mark.django_db
def test_edge_case_folio_inexistente_devuelve_404(client):
    response = client.get(reverse("citas:detalle", kwargs={"folio": "C-999999"}))
    assert response.status_code == 404
