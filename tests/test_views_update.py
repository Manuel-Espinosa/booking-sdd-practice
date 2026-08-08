import datetime

import pytest
from django.urls import reverse
from django.utils import timezone

from citas.models import Cita


@pytest.mark.django_db
def test_formulario_de_edicion_precarga_datos(client, crear_cita):
    cita = crear_cita(paciente="Elena Vargas")

    response = client.get(reverse("citas:editar", kwargs={"folio": cita.folio}))

    assert response.status_code == 200
    assert response.context["form"].initial["paciente"] == "Elena Vargas"


@pytest.mark.django_db
def test_ca09_edicion_valida_persiste_cambios(client, crear_cita, hora_base):
    cita = crear_cita(fecha_hora=hora_base, motivo="Motivo original")
    nueva_fecha = hora_base + datetime.timedelta(days=1)

    response = client.post(
        reverse("citas:editar", kwargs={"folio": cita.folio}),
        {
            "paciente": cita.paciente,
            "telefono": cita.telefono,
            "fecha_hora": nueva_fecha.strftime("%Y-%m-%dT%H:%M"),
            "motivo": "Motivo actualizado",
            "notas": "",
        },
    )

    cita.refresh_from_db()
    assert response.status_code == 302
    assert cita.motivo == "Motivo actualizado"
    assert cita.fecha_hora == nueva_fecha


@pytest.mark.django_db
def test_ca10_edicion_con_traslape_se_rechaza(client, crear_cita, hora_base):
    cita_a = crear_cita(fecha_hora=hora_base)
    otra_hora = hora_base + datetime.timedelta(hours=2)
    cita_b = crear_cita(fecha_hora=otra_hora)

    response = client.post(
        reverse("citas:editar", kwargs={"folio": cita_b.folio}),
        {
            "paciente": cita_b.paciente,
            "telefono": cita_b.telefono,
            "fecha_hora": hora_base.strftime("%Y-%m-%dT%H:%M"),  # ocupada por cita_a
            "motivo": cita_b.motivo,
            "notas": "",
        },
    )

    cita_b.refresh_from_db()
    assert response.status_code == 200  # re-renderiza con error, no redirige
    assert cita_b.fecha_hora == otra_hora  # no se modificó
    assert "fecha_hora" in response.context["form"].errors


@pytest.mark.django_db
def test_edita_sin_cambiar_fecha_no_se_autorrechaza(client, crear_cita, hora_base):
    cita = crear_cita(fecha_hora=hora_base, motivo="Motivo original")

    response = client.post(
        reverse("citas:editar", kwargs={"folio": cita.folio}),
        {
            "paciente": cita.paciente,
            "telefono": cita.telefono,
            "fecha_hora": hora_base.strftime("%Y-%m-%dT%H:%M"),  # misma fecha_hora
            "motivo": "Motivo actualizado sin mover el horario",
            "notas": "",
        },
    )

    cita.refresh_from_db()
    assert response.status_code == 302
    assert cita.motivo == "Motivo actualizado sin mover el horario"
