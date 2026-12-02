from dataclasses import dataclass
from uuid import uuid4


@dataclass(frozen=True)
class TutoriaPersonal:
    """Hueco semanal que un profesor reserva con un alumno concreto."""

    email_alumno: str
    email_profesor: str
    dia: int
    inicio: str
    fin: str
    cuatrimestre: int
    lugar: str = ""
    id: str | None = None

    def con_id(self) -> "TutoriaPersonal":
        if self.id:
            return self
        return TutoriaPersonal(
            email_alumno=self.email_alumno,
            email_profesor=self.email_profesor,
            dia=self.dia,
            inicio=self.inicio,
            fin=self.fin,
            cuatrimestre=self.cuatrimestre,
            lugar=self.lugar,
            id=uuid4().hex,
        )
