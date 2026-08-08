# Feature Specification: Administración de Citas

**Feature Branch**: `001-administracion-citas`

**Created**: 2026-08-08

**Status**: Draft

**Input**: Actividad 2, Parcial 3, Programación Avanzada (Maestría UPT). Práctica de
Spec-Driven Development con GitHub Spec Kit: construir un CRUD simple de Citas para un
único actor Administrativo, sin autenticación (ver `docs/adr/0001-sin-autenticacion.md`
y el glosario en `CONTEXT.md`).

## Problema

El Administrativo de un consultorio necesita un lugar único para registrar, consultar,
reprogramar y cancelar Citas de pacientes, evitando que dos Citas activas queden
agendadas en el mismo horario exacto. Hoy no existe ningún sistema — se busca la
versión mínima viable de ese sistema, no una plataforma completa de gestión clínica.

## Objetivo

Ofrecer un CRUD web de 3 vistas (lista, formulario crear/editar, detalle) sobre la
entidad Cita, con un ciclo de vida de estados controlado y con la regla de no-traslape
de horarios aplicada de forma consistente al crear y al editar.

## Actores

- **Administrativo** (único actor, sin login — ver ADR-0001): crea, confirma, marca
  como atendida, edita y cancela/elimina Citas.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Registrar una nueva Cita (Priority: P1)

El Administrativo registra una Cita nueva capturando los datos del paciente, la fecha
y hora deseada y el motivo. El sistema le asigna un Folio único automáticamente y deja
la Cita en estado Pendiente.

**Why this priority**: Es la operación fundacional — sin poder crear Citas no hay
sistema. Es el mínimo indispensable para que el Administrativo empiece a usar la
herramienta.

**Independent Test**: Se puede probar por completo llenando el formulario de creación
con datos válidos y verificando que la Cita aparece en la lista con Folio asignado y
Estado "Pendiente".

**Acceptance Scenarios**:

1. **Given** el formulario de creación de Cita vacío, **When** el Administrativo
   captura paciente, teléfono, fecha_hora y motivo válidos y envía el formulario,
   **Then** el sistema crea la Cita, le asigna un Folio único autogenerado y la deja
   en estado Pendiente. (CA-01)
2. **Given** una Cita activa (Estado distinto de Cancelada) ya registrada en una
   fecha_hora exacta, **When** el Administrativo intenta crear otra Cita en esa misma
   fecha_hora exacta, **Then** el sistema rechaza el guardado y muestra un mensaje de
   error claro señalando el traslape, sin crear la segunda Cita. (CA-02)
3. **Given** una Cita Cancelada ya registrada en una fecha_hora exacta, **When** el
   Administrativo crea una nueva Cita en esa misma fecha_hora, **Then** el sistema la
   permite (una Cita Cancelada no cuenta como traslape). (CA-03)

---

### User Story 2 - Consultar y avanzar el estado de una Cita (Priority: P2)

El Administrativo consulta la lista de Citas, entra al detalle de una y la mueve por
su ciclo de vida (Pendiente → Confirmada → Atendida), o la cancela cuando corresponde.

**Why this priority**: Una vez que existen Citas, el valor central del sistema es dar
seguimiento a su estado día a día; es la operación que más se repite.

**Independent Test**: Se puede probar por completo abriendo el detalle de una Cita
Pendiente existente, confirmándola, y verificando que su Estado cambia a Confirmada
tanto en el detalle como en la lista.

**Acceptance Scenarios**:

1. **Given** una Cita en estado Pendiente, **When** el Administrativo la confirma
   desde su detalle, **Then** el Estado cambia a Confirmada. (CA-04)
2. **Given** una Cita en estado Confirmada, **When** el Administrativo la marca como
   atendida, **Then** el Estado cambia a Atendida. (CA-05)
3. **Given** una Cita en estado Pendiente o Confirmada, **When** el Administrativo la
   cancela, **Then** el Estado cambia a Cancelada. (CA-06)
4. **Given** una Cita en estado Atendida, **When** el Administrativo intenta
   cancelarla, **Then** el sistema rechaza la transición porque Atendida es un estado
   final que no admite cancelación. (CA-07)
5. **Given** la lista de Citas con varios registros, **When** el Administrativo la
   consulta, **Then** ve folio, paciente, fecha_hora y estado de cada una, con
   acciones para ver detalle y eliminar. (CA-08)

---

### User Story 3 - Editar o eliminar una Cita existente (Priority: P3)

El Administrativo corrige datos de una Cita ya registrada (p.ej. reprogramar la
fecha_hora, corregir el teléfono) reutilizando el mismo formulario de creación, o la
elimina definitivamente cuando ya no debe conservarse.

**Why this priority**: Es una operación de corrección/mantenimiento, necesaria pero
menos frecuente que registrar y dar seguimiento a Citas.

**Independent Test**: Se puede probar por completo editando la fecha_hora de una Cita
existente a un horario libre y verificando que el cambio se refleja en el detalle; y
por separado, eliminando una Cita y verificando que desaparece de la lista.

**Acceptance Scenarios**:

1. **Given** una Cita existente, **When** el Administrativo edita su fecha_hora hacia
   un horario sin traslape y guarda, **Then** el sistema actualiza la Cita con los
   nuevos datos. (CA-09)
2. **Given** una Cita existente y otra Cita activa ya registrada en cierta
   fecha_hora, **When** el Administrativo edita la primera para moverla a esa misma
   fecha_hora, **Then** el sistema rechaza el guardado por traslape, igual que al
   crear. (CA-10)
3. **Given** una Cita existente, **When** el Administrativo la elimina desde la lista
   o el detalle, **Then** el sistema la borra y deja de aparecer en la lista. (CA-11)

---

### Edge Cases

- ¿Qué pasa si el Administrativo intenta editar una Cita y deja la misma fecha_hora
  que ya tenía? El sistema debe permitirlo (una Cita no puede traslaparse consigo
  misma).
- ¿Qué pasa si se intenta guardar una Cita sin paciente, sin fecha_hora o sin motivo?
  El sistema rechaza el guardado y señala los campos obligatorios faltantes.
- ¿Qué pasa si se solicita el detalle de un Folio que no existe? El sistema responde
  404.
- ¿Qué pasa con las notas? Son opcionales; su ausencia nunca bloquea el guardado.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: El sistema DEBE permitir registrar una nueva Cita capturando paciente,
  teléfono, fecha_hora, motivo y notas (opcional).
- **FR-002**: El sistema DEBE asignar automáticamente un Folio único a cada Cita
  nueva, sin intervención del Administrativo.
- **FR-003**: El sistema DEBE iniciar toda Cita nueva en estado Pendiente.
- **FR-004**: El sistema DEBE permitir listar todas las Citas mostrando folio,
  paciente, fecha_hora y estado.
- **FR-005**: El sistema DEBE permitir consultar el detalle completo de una Cita
  (todos sus campos) a partir de su Folio.
- **FR-006**: El sistema DEBE permitir editar los datos de una Cita existente
  reutilizando el mismo formulario usado para crear.
- **FR-007**: El sistema DEBE permitir eliminar una Cita existente desde la lista o
  desde su detalle.
- **FR-008**: El sistema DEBE permitir transicionar el Estado de una Cita según su
  ciclo de vida válido (ver RN-002).
- **FR-009**: El sistema DEBE rechazar el guardado (creación o edición) de una Cita
  cuando exista traslape (ver RN-001), mostrando un mensaje de error claro.
- **FR-010**: El sistema NO DEBE requerir autenticación ni login para ninguna
  operación (ver ADR-0001).

### Business Rules

- **RN-001 (No traslape)**: El sistema rechaza crear o editar una Cita si ya existe
  otra Cita con Estado distinto de "Cancelada" en la misma fecha_hora exacta. La Cita
  que se está editando no se compara consigo misma. Esta regla se valida a nivel de
  formulario/modelo Django (`clean()`), no únicamente como constraint de base de
  datos, y produce un mensaje de error legible para el Administrativo.
- **RN-002 (Ciclo de vida de Estado)**: Toda Cita nueva inicia en Pendiente. Las
  transiciones válidas son: Pendiente → Confirmada, Confirmada → Atendida, Pendiente →
  Cancelada, Confirmada → Cancelada. Atendida es un estado final: no admite ninguna
  transición posterior, en particular no admite cancelación.
- **RN-003 (Folio)**: El Folio es único, autogenerado por el sistema y no editable por
  el Administrativo.

### Key Entities

- **Cita**: representa un compromiso de atención en una fecha y hora específica.
  Atributos: `folio` (único, autogenerado), `paciente` (texto), `telefono` (texto),
  `fecha_hora` (fecha y hora), `motivo` (texto corto), `estado` (Pendiente |
  Confirmada | Atendida | Cancelada), `notas` (texto opcional).

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: El Administrativo puede registrar una Cita nueva capturando el
  formulario en menos de 1 minuto, sin necesitar ayuda externa.
- **SC-002**: El sistema rechaza el 100% de los intentos de crear o editar una Cita
  que produzcan traslape con otra Cita activa (RN-001), verificado por prueba
  automática.
- **SC-003**: El 100% de las Citas nuevas quedan con Folio único asignado y Estado
  Pendiente al guardarse, verificado por prueba automática.
- **SC-004**: El 100% de las reglas de negocio (RN-001, RN-002, RN-003) y de los
  criterios de aceptación (CA-01 a CA-11) tiene al menos una prueba automática
  asociada y registrada en la matriz de trazabilidad.
- **SC-005**: `docker compose up` deja las 3 vistas (lista, formulario, detalle)
  respondiendo HTTP 200 sin pasos manuales adicionales.

## Assumptions

- Un solo Administrativo usa el sistema a la vez en el contexto de esta práctica; no
  se especifican requisitos de concurrencia ni de bloqueo optimista más allá de la
  validación de traslape en cada guardado.
- El campo `paciente` es texto libre (no se modela una entidad Paciente separada ni se
  valida contra un padrón externo); está fuera del alcance de esta actividad.
- No se requiere historial de cambios de una Cita (auditoría) — solo su estado actual.
- El volumen esperado de Citas es bajo (uso de consultorio), por lo que SQLite es
  suficiente como base de datos (ver stack técnico en `plan.md`).
- Eliminar una Cita es un borrado físico (no lógico); no se pidió papelera ni
  recuperación de Citas eliminadas.
