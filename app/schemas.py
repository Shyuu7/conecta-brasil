from pydantic import BaseModel

class RequisicaoRede(BaseModel):
    caminho_arquivo: str

    model_config = {
        "json_schema_extra": {
            "example": {
                "caminho_arquivo": "dados/rede.txt"
            }
        }
    }

class RequisicaoConectividade(BaseModel):
    origem: int
    destino: int

    model_config = {
        "json_schema_extra": {
            "example": {
                "origem": 1,
                "destino": 7
            }
        }
    }