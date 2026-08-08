from django.core.exceptions import ValidationError
from django.db import models


class Cita(models.Model):
    """Compromiso de atención en una fecha y hora específica.

    Ver CONTEXT.md para el glosario de dominio (Cita, Folio, Estado,
    Administrativo, Traslape) y specs/001-administracion-citas/spec.md
    para los requisitos funcionales (FR) y reglas de negocio (RN) que
    este modelo implementa.
    """

    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        CONFIRMADA = "CONFIRMADA", "Confirmada"
        ATENDIDA = "ATENDIDA", "Atendida"
        CANCELADA = "CANCELADA", "Cancelada"

    # RN-002: grafo de transiciones válidas del ciclo de vida de una Cita.
    TRANSICIONES_VALIDAS = {
        Estado.PENDIENTE: {Estado.CONFIRMADA, Estado.CANCELADA},
        Estado.CONFIRMADA: {Estado.ATENDIDA, Estado.CANCELADA},
        Estado.ATENDIDA: set(),
        Estado.CANCELADA: set(),
    }

    folio = models.CharField(max_length=20, unique=True, editable=False, blank=True)
    paciente = models.CharField(max_length=150)
    telefono = models.CharField(max_length=30)
    fecha_hora = models.DateTimeField()
    motivo = models.CharField(max_length=200)
    estado = models.CharField(
        max_length=20, choices=Estado.choices, default=Estado.PENDIENTE
    )
    notas = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["fecha_hora"]

    def __str__(self):
        return f"{self.folio} - {self.paciente} ({self.get_estado_display()})"

    def _generar_folio(self):
        """Folio autogenerado y único (RN-003). Formato C-000001, secuencial."""
        ultimo = Cita.objects.order_by("-id").first()
        siguiente = (ultimo.id + 1) if ultimo else 1
        candidato = f"C-{siguiente:06d}"
        # Por si hubo folios liberados/huecos, garantiza unicidad de todas formas.
        while Cita.objects.filter(folio=candidato).exists():
            siguiente += 1
            candidato = f"C-{siguiente:06d}"
        return candidato

    def puede_transicionar_a(self, nuevo_estado):
        """RN-002: ¿es válida la transición estado actual -> nuevo_estado?"""
        return nuevo_estado in self.TRANSICIONES_VALIDAS.get(self.estado, set())

    def clean(self):
        super().clean()
        if self.fecha_hora is None:
            return
        # RN-001 (no traslape): rechaza si existe otra Cita activa (estado
        # distinto de Cancelada) en la misma fecha_hora exacta. La propia
        # Cita (al editar) no se compara consigo misma.
        traslape = (
            Cita.objects.exclude(pk=self.pk)
            .filter(fecha_hora=self.fecha_hora)
            .exclude(estado=Cita.Estado.CANCELADA)
            .exists()
        )
        if traslape:
            raise ValidationError(
                {
                    "fecha_hora": (
                        "Ya existe una Cita activa registrada en esa fecha y "
                        "hora exacta. Elige otro horario o cancela la Cita "
                        "existente antes de reprogramar."
                    )
                }
            )

    def save(self, *args, **kwargs):
        if not self.folio:
            self.folio = self._generar_folio()
        super().save(*args, **kwargs)
