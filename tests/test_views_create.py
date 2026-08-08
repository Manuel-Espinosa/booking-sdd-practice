import pytest
from django.urls import reverse

from citas.models import Cita


@pytest.mark.django_db
def test_formulario_de_creacion_responde_200(client):
    response = client.get(reverse("citas:crear"))
    assert response.status_code == 200


@pytest.mark.django_db
def test_ca01_post_valido_crea_cita_con_folio_y_pendiente(client):
    response = client.post(
        reverse("citas:crear"),
        {
            "paciente": "Carla Mendez",
            "telefono": "7719990000",
            "fecha_hora": "2026-09-05T09:00",
            "motivo": "Consulta general",
            "notas": "",
        },
    )

    assert Cita.objects.count() == 1
    cita = Cita.objects.first()
    assert response.status_code == 302
    assert response.url == reverse("citas:detalle", kwargs={"folio": cita.folio})
    assert cita.estado == Cita.Estado.PENDIENTE
    assert cita.folio


@pytest.mark.django_db
def test_ca02_post_con_traslape_rechaza_y_no_crea_segunda_cita(client, crear_cita, hora_base):
    crear_cita(fecha_hora=hora_base)

    response = client.post(
        reverse("citas:crear"),
        {
            "paciente": "Otro Paciente",
            "telefono": "7711112222",
            "fecha_hora": hora_base.strftime("%Y-%m-%dT%H:%M"),
            "motivo": "Otra consulta",
            "notas": "",
        },
    )

    assert response.status_code == 200  # re-renderiza el formulario, no redirige
    assert Cita.objects.count() == 1  # no se creó la segunda cita
    assert "fecha_hora" in response.context["form"].errors
