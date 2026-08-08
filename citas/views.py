from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import CitaForm
from .models import Cita


class CitaListView(ListView):
    """Vista 1: lista de citas (FR-004, CA-08)."""

    model = Cita
    template_name = "citas/cita_list.html"
    context_object_name = "citas"


class CitaDetailView(DetailView):
    """Vista 3: detalle de una cita (FR-005)."""

    model = Cita
    template_name = "citas/cita_detail.html"
    context_object_name = "cita"
    slug_field = "folio"
    slug_url_kwarg = "folio"


class CitaCreateView(CreateView):
    """Vista 2 (modo creación): registrar una cita nueva (FR-001, CA-01/02/03)."""

    model = Cita
    form_class = CitaForm
    template_name = "citas/cita_form.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Cita {self.object.folio} registrada correctamente.")
        return response

    def get_success_url(self):
        return reverse("citas:detalle", kwargs={"folio": self.object.folio})


class CitaUpdateView(UpdateView):
    """Vista 2 (modo edición): reutiliza el mismo formulario (FR-006, CA-09/10)."""

    model = Cita
    form_class = CitaForm
    template_name = "citas/cita_form.html"
    slug_field = "folio"
    slug_url_kwarg = "folio"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Cita {self.object.folio} actualizada correctamente.")
        return response

    def get_success_url(self):
        return reverse("citas:detalle", kwargs={"folio": self.object.folio})


class CitaDeleteView(DeleteView):
    """Eliminar una cita (FR-007, CA-11)."""

    model = Cita
    template_name = "citas/cita_confirm_delete.html"
    slug_field = "folio"
    slug_url_kwarg = "folio"
    success_url = reverse_lazy("citas:lista")

    def form_valid(self, form):
        messages.success(self.request, f"Cita {self.get_object().folio} eliminada.")
        return super().form_valid(form)


def _transicionar(request, folio, nuevo_estado, verbo):
    """Aplica una transición de estado validando RN-002 (CA-04..CA-07)."""
    cita = get_object_or_404(Cita, folio=folio)
    if cita.puede_transicionar_a(nuevo_estado):
        cita.estado = nuevo_estado
        cita.full_clean()
        cita.save()
        messages.success(request, f"Cita {cita.folio} {verbo}.")
    else:
        messages.error(
            request,
            f"No se puede pasar la Cita {cita.folio} de "
            f"{cita.get_estado_display()} a {Cita.Estado(nuevo_estado).label}.",
        )
    return redirect("citas:detalle", folio=cita.folio)


def cita_confirmar(request, folio):
    return _transicionar(request, folio, Cita.Estado.CONFIRMADA, "confirmada")


def cita_atender(request, folio):
    return _transicionar(request, folio, Cita.Estado.ATENDIDA, "marcada como atendida")


def cita_cancelar(request, folio):
    return _transicionar(request, folio, Cita.Estado.CANCELADA, "cancelada")
