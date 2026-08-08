from django import forms

from .models import Cita


class CitaForm(forms.ModelForm):
    """Formulario único reutilizado para crear y editar Citas (FR-006).

    El folio y el estado no se editan aquí: el folio se autogenera (RN-003)
    y el estado se controla con las vistas/acciones de transición (RN-002).
    """

    class Meta:
        model = Cita
        fields = ["paciente", "telefono", "fecha_hora", "motivo", "notas"]
        widgets = {
            "paciente": forms.TextInput(attrs={"class": "form-control"}),
            "telefono": forms.TextInput(attrs={"class": "form-control"}),
            "fecha_hora": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "motivo": forms.TextInput(attrs={"class": "form-control"}),
            "notas": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["fecha_hora"].input_formats = ["%Y-%m-%dT%H:%M"]
        self.fields["notas"].required = False
