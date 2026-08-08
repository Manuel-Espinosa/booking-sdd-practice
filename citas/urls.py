from django.urls import path

from . import views

app_name = "citas"

urlpatterns = [
    path("", views.CitaListView.as_view(), name="lista"),
    path("nueva/", views.CitaCreateView.as_view(), name="crear"),
    path("<str:folio>/", views.CitaDetailView.as_view(), name="detalle"),
    path("<str:folio>/editar/", views.CitaUpdateView.as_view(), name="editar"),
    path("<str:folio>/eliminar/", views.CitaDeleteView.as_view(), name="eliminar"),
    path("<str:folio>/confirmar/", views.cita_confirmar, name="confirmar"),
    path("<str:folio>/atender/", views.cita_atender, name="atender"),
    path("<str:folio>/cancelar/", views.cita_cancelar, name="cancelar"),
]
