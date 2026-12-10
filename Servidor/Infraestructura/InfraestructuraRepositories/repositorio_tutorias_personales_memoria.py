from dataclasses import replace

from Servidor.Dominio.DominioEntities.tutoria_personal import TutoriaPersonal
from Servidor.Infraestructura.InfraestructuraRepositories.repositorio_tutorias_personales import (
    RepositorioTutoriasPersonales,
)


class RepositorioTutoriasPersonalesMemoria(RepositorioTutoriasPersonales):
    def __init__(self):
        self._por_id: dict[str, TutoriaPersonal] = {}

    def de_alumno(self, email: str) -> list[TutoriaPersonal]:
        clave = email.strip().lower()
        return [tutoria for tutoria in self._por_id.values() if tutoria.email_alumno == clave]

    def de_profesor(self, email: str) -> list[TutoriaPersonal]:
        clave = email.strip().lower()
        return [tutoria for tutoria in self._por_id.values() if tutoria.email_profesor == clave]

    def obtener(self, tutoria_id: str) -> TutoriaPersonal | None:
        return self._por_id.get(tutoria_id)

    def guardar(self, tutoria: TutoriaPersonal) -> TutoriaPersonal:
        con_id = tutoria.con_id()
        assert con_id.id is not None
        self._por_id[con_id.id] = con_id
        return con_id

    def eliminar(self, tutoria_id: str) -> bool:
        return self._por_id.pop(tutoria_id, None) is not None

    def cambiar_email(self, email_actual: str, email_nuevo: str) -> None:
        actual = email_actual.strip().lower()
        nuevo = email_nuevo.strip().lower()
        for tutoria_id, tutoria in list(self._por_id.items()):
            alumno = nuevo if tutoria.email_alumno == actual else tutoria.email_alumno
            profesor = nuevo if tutoria.email_profesor == actual else tutoria.email_profesor
            if alumno != tutoria.email_alumno or profesor != tutoria.email_profesor:
                self._por_id[tutoria_id] = replace(
                    tutoria, email_alumno=alumno, email_profesor=profesor
                )
