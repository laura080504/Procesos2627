from abc import ABC, abstractmethod

from Servidor.Dominio.DominioEntities.tutoria_personal import TutoriaPersonal


class RepositorioTutoriasPersonales(ABC):
    @abstractmethod
    def de_alumno(self, email: str) -> list[TutoriaPersonal]: ...

    def de_profesor(self, email: str) -> list[TutoriaPersonal]: ...

    @abstractmethod
    def obtener(self, tutoria_id: str) -> TutoriaPersonal | None: ...

    @abstractmethod
    def guardar(self, tutoria: TutoriaPersonal) -> TutoriaPersonal: ...

    @abstractmethod
    def eliminar(self, tutoria_id: str) -> bool: ...

    @abstractmethod
    def cambiar_email(self, email_actual: str, email_nuevo: str) -> None: ...
