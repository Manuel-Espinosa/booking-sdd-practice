# Administración de Citas

Sistema CRUD para que un Administrativo registre, consulte, actualice y cancele Citas. Construido como práctica de Spec-Driven Development (Parcial 3, Actividad 2) usando GitHub Spec Kit.

## Language

**Cita**:
Un compromiso de atención en una fecha y hora específica, identificado por un Folio único y con un Estado.
_Avoid_: Appointment, reservación, turno

**Folio**:
Identificador único autogenerado que permite consultar una Cita posteriormente.
_Avoid_: ID, número de cita

**Estado**:
El punto del ciclo de vida en que se encuentra una Cita: Pendiente, Confirmada, Atendida o Cancelada.
_Avoid_: Status, situación

**Administrativo**:
El único actor del sistema. Gestiona el ciclo completo de las Citas: las crea, confirma, marca como atendidas o cancela.
_Avoid_: Admin, recepcionista, usuario, paciente

**Traslape**:
Condición en la que dos Citas activas (Estado distinto de Cancelada) comparten la misma fecha y hora exacta. El sistema la rechaza al crear o editar.
_Avoid_: Duplicado, choque de horario, overlap
