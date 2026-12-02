from pydantic import BaseModel, ConfigDict, Field


class TutoriaPersonalEntrada(BaseModel):
    dia: int
    inicio: str
    fin: str
    cuatrimestre: int
    lugar: str = ""


class TutoriaPersonalSalida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email_profesor: str
    dia: int
    inicio: str
    fin: str
    cuatrimestre: int
    lugar: str = Field(default="")
