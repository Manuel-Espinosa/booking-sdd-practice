from django.contrib import admin

from .models import Cita


@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = ("folio", "paciente", "fecha_hora", "estado")
    list_filter = ("estado",)
    search_fields = ("folio", "paciente", "telefono")
    readonly_fields = ("folio",)
