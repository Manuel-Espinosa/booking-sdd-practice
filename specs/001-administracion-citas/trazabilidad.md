# Matriz de Trazabilidad

Conecta cada Requisito Funcional (FR), Regla de Negocio (RN) y Criterio de Aceptación
(CA) de [`spec.md`](./spec.md) con el componente real que lo implementa y la prueba
automática real que lo verifica. Todas las pruebas viven en `tests/` y se ejecutan con
`uv run pytest -v` (23 passed).

| Requisito | Regla | Criterio | Componente | Prueba | Estado |
|---|---|---|---|---|---|
| FR-001 (registrar Cita) | — | CA-01 | `citas/forms.py::CitaForm`, `citas/views.py::CitaCreateView` | `tests/test_views_create.py::test_ca01_post_valido_crea_cita_con_folio_y_pendiente` | Cumple |
| FR-002 (folio autogenerado) | RN-003 | CA-01 | `citas/models.py::Cita._generar_folio`, `Cita.save()` | `tests/test_models.py::test_ca01_registro_valido_asigna_folio_y_estado_pendiente` | Cumple |
| FR-003 (nueva Cita inicia Pendiente) | RN-002 | CA-01 | `citas/models.py::Cita` (`estado` default `Estado.PENDIENTE`) | `tests/test_models.py::test_ca01_registro_valido_asigna_folio_y_estado_pendiente` | Cumple |
| FR-004 (listar Citas) | — | CA-08 | `citas/views.py::CitaListView`, `citas/templates/citas/cita_list.html` | `tests/test_views_list.py::test_ca08_lista_muestra_folio_paciente_fecha_hora_y_estado` | Cumple |
| FR-005 (detalle completo) | — | — | `citas/views.py::CitaDetailView`, `citas/templates/citas/cita_detail.html` | `tests/test_views_detail.py::test_fr005_detalle_muestra_todos_los_campos`; edge case: `tests/test_views_detail.py::test_edge_case_folio_inexistente_devuelve_404` | Cumple |
| FR-006 (editar con mismo formulario) | — | CA-09 | `citas/views.py::CitaUpdateView` (reutiliza `CitaForm` y `cita_form.html`) | `tests/test_views_update.py::test_formulario_de_edicion_precarga_datos`, `tests/test_views_update.py::test_ca09_edicion_valida_persiste_cambios` | Cumple |
| FR-007 (eliminar Cita) | — | CA-11 | `citas/views.py::CitaDeleteView` | `tests/test_views_estado.py::test_ca11_eliminar_cita_la_quita_de_la_lista` | Cumple |
| FR-008 (transicionar Estado) | RN-002 | CA-04, CA-05, CA-06, CA-07 | `citas/models.py::Cita.puede_transicionar_a`, `citas/views.py::_transicionar` (`cita_confirmar`, `cita_atender`, `cita_cancelar`) | `tests/test_models.py::test_rn002_transiciones_validas_del_ciclo_de_vida`; `tests/test_views_estado.py::test_ca04_confirmar_pendiente_pasa_a_confirmada`, `::test_ca05_atender_confirmada_pasa_a_atendida`, `::test_ca06_cancelar_desde_pendiente_o_confirmada`, `::test_ca07_cancelar_una_cita_atendida_se_rechaza` | Cumple |
| FR-009 (rechazar traslape al guardar) | RN-001 | CA-02, CA-03, CA-10 | `citas/models.py::Cita.clean()` (ejecutado vía `ModelForm.is_valid()` en `CitaForm`) | `tests/test_models.py::test_ca02_rechaza_traslape_de_horario_al_crear`, `::test_ca03_permite_horario_de_cita_cancelada`; `tests/test_views_create.py::test_ca02_post_con_traslape_rechaza_y_no_crea_segunda_cita`; `tests/test_views_update.py::test_ca10_edicion_con_traslape_se_rechaza`, `::test_edita_sin_cambiar_fecha_no_se_autorrechaza` | Cumple |
| FR-010 (sin autenticación) | — | — | `config/urls.py`, `citas/urls.py`, `citas/views.py` (ninguna vista usa `login_required` ni middleware de auth); ver `docs/adr/0001-sin-autenticacion.md` | Todo `tests/test_views_*.py` usa `django.test.Client` sin login y obtiene 200/302 (nunca redirección a login) | Cumple |
| — | RN-001 (no traslape) | CA-02, CA-03, CA-10 | `citas/models.py::Cita.clean()` | `tests/test_models.py::test_ca02_rechaza_traslape_de_horario_al_crear`, `::test_ca03_permite_horario_de_cita_cancelada`, `::test_editar_una_cita_sin_cambiar_su_fecha_no_se_autorrechaza` | Cumple |
| — | RN-002 (ciclo de vida de Estado) | CA-04, CA-05, CA-06, CA-07 | `citas/models.py::Cita.TRANSICIONES_VALIDAS`, `Cita.puede_transicionar_a` | `tests/test_models.py::test_rn002_transiciones_validas_del_ciclo_de_vida` | Cumple |
| — | RN-003 (folio único autogenerado) | CA-01 | `citas/models.py::Cita._generar_folio` | `tests/test_models.py::test_rn003_folio_es_unico_entre_varias_citas` | Cumple |
| — | — | CA-01 (crear asigna folio y Pendiente) | `citas/models.py::Cita`, `citas/views.py::CitaCreateView` | `tests/test_models.py::test_ca01_registro_valido_asigna_folio_y_estado_pendiente`, `tests/test_views_create.py::test_ca01_post_valido_crea_cita_con_folio_y_pendiente` | Cumple |
| — | — | CA-02 (rechaza traslape al crear) | `citas/models.py::Cita.clean()` | `tests/test_models.py::test_ca02_rechaza_traslape_de_horario_al_crear`, `tests/test_views_create.py::test_ca02_post_con_traslape_rechaza_y_no_crea_segunda_cita` | Cumple |
| — | — | CA-03 (Cancelada no cuenta como traslape) | `citas/models.py::Cita.clean()` | `tests/test_models.py::test_ca03_permite_horario_de_cita_cancelada` | Cumple |
| — | — | CA-04 (Pendiente → Confirmada) | `citas/views.py::cita_confirmar` | `tests/test_views_estado.py::test_ca04_confirmar_pendiente_pasa_a_confirmada` | Cumple |
| — | — | CA-05 (Confirmada → Atendida) | `citas/views.py::cita_atender` | `tests/test_views_estado.py::test_ca05_atender_confirmada_pasa_a_atendida` | Cumple |
| — | — | CA-06 (Pendiente/Confirmada → Cancelada) | `citas/views.py::cita_cancelar` | `tests/test_views_estado.py::test_ca06_cancelar_desde_pendiente_o_confirmada` (parametrizada) | Cumple |
| — | — | CA-07 (Atendida no admite Cancelada) | `citas/models.py::Cita.puede_transicionar_a`, `citas/views.py::_transicionar` | `tests/test_views_estado.py::test_ca07_cancelar_una_cita_atendida_se_rechaza` | Cumple |
| — | — | CA-08 (lista con folio/paciente/fecha_hora/estado) | `citas/views.py::CitaListView`, `citas/templates/citas/cita_list.html` | `tests/test_views_list.py::test_ca08_lista_muestra_folio_paciente_fecha_hora_y_estado` | Cumple |
| — | — | CA-09 (edición válida persiste) | `citas/views.py::CitaUpdateView` | `tests/test_views_update.py::test_ca09_edicion_valida_persiste_cambios` | Cumple |
| — | — | CA-10 (edición con traslape se rechaza) | `citas/models.py::Cita.clean()`, `citas/views.py::CitaUpdateView` | `tests/test_views_update.py::test_ca10_edicion_con_traslape_se_rechaza` | Cumple |
| — | — | CA-11 (eliminar Cita) | `citas/views.py::CitaDeleteView` | `tests/test_views_estado.py::test_ca11_eliminar_cita_la_quita_de_la_lista` | Cumple |

## Resumen

- **Requisitos funcionales (FR-001..FR-010):** 10/10 con componente y prueba real. Cumple.
- **Reglas de negocio (RN-001..RN-003):** 3/3 con componente y prueba real. Cumple.
- **Criterios de aceptación (CA-01..CA-11):** 11/11 con prueba real. Cumple.
- **Total de pruebas automáticas:** 23 (`uv run pytest -v`), todas en verde.
- **SC-004** de `spec.md` ("100% de RN y CA con prueba automática asociada") queda
  verificado por esta misma tabla — ninguna fila queda sin prueba.
