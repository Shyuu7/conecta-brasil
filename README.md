# Conecta Brasil - Expansão da Rede Nacional

Sistema de otimização de infraestrutura de fibra óptica baseado no algoritmo de Kruskal e na estrutura de dados Union-Find, implementado em Python.

O projeto recebe um arquivo com os municípios e as possíveis conexões (com seus respectivos custos), calcula a Árvore Geradora Mínima (MST) para conectar todos os municípios com o menor custo possível, e gera relatórios detalhados. O sistema também é capaz de identificar quando a rede é inviável (desconectada).

## Funcionalidades

- Leitura em *streaming* de arquivos de rede de grandes dimensões.
- Algoritmo de Kruskal implementado manualmente.
- Estrutura Union-Find implementada manualmente e com otimizações de ponteiros de raízes e modos de junção de conjuntos.
- Prevenção de ciclos redundantes na rede.
- Identificação de redes inviáveis e listagem de grupos isolados.
- Relatório financeiro de economia gerada.
- Consulta de conectividade entre dois municípios em tempo quase constante.
- Geração de histórico passo a passo das conexões selecionadas.
- Avaliação experimental automatizada com múltiplos cenários.

## Tecnologias utilizadas

- Python 3.11 ou superior
- FastAPI (exposição dos endpoints)
- Uvicorn (servidor ASGI)
- Pytest (testes automatizados)
- `tracemalloc` (medição de memória)
- `uv` (gerenciamento de dependências)

## Estrutura do projeto

```text
conecta-brasil/
├── app/
│   ├── __init__.py
│   ├── main.py           # Rotas da API FastAPI
│   ├── kruskal.py        # Lógica do algoritmo de Kruskal
│   ├── union_find.py     # Estrutura de dados Union-Find
│   └── schemas.py        # Modelos Pydantic
├── dados/
│   ├── .gitkeep
│   └── (Arquivos de input e relatórios gerados)
├── tests/
│   ├── configuracoes.json
│   └── test_experimento.py
├── util/
│   └── gerar_rede.py (gerador de dados sintéticos)
├── pyproject.toml
├── run.py
└── README.md
```

## Pré-requisitos e instalação

- Python 3.11 ou superior
- Ambiente virtual (opcional)

Na raiz do projeto, crie e ative o ambiente virtual:

```powershell
uv venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
uv sync
```

## Geração dos dados de teste

Os arquivos de rede não estão versionados no Git para não pesar o repositório. Para gerar os cenários de teste exigidos pelo enunciado (A, B, C e o cenário inviável D), execute:

```powershell
uv run python util/gerar_rede.py
```

Isso criará os seguintes arquivos na pasta dados/:

- `rede.txt` — cópia do cenário A com 100 municípios;
- `rede_A.txt` — cenário A;
- `rede_B.txt` — cenário B com 5.000 municípios;
- `rede_C.txt` — cenário C com 50.000 municípios;
- `rede_D_Desconectada.txt` — cenário de inviabilidade.

## Execução da API

Execute o servidor:

```powershell
uv run python run.py
```

A API estará disponível em <http://127.0.0.1:8000>.  
A documentação interativa (Swagger) estará disponível em <http://127.0.0.1:8000/docs>.

## Endpoints

### 1. Processar rede

**Método:** `POST /processar-rede`

Recebe o caminho de um arquivo .txt e calcula a Árvore Geradora Mínima.

Exemplo de corpo:

```json
{
  "caminho_arquivo": "dados/rede_A.txt"
}
```

O que ele faz:

- Lê o arquivo de rede linha a linha.
- Ordena as conexões pelo custo e aplica o algoritmo de Kruskal.
- Gera o arquivo `dados/saida_TIMESTAMP.txt` com o custo total, as conexões escolhidas e a economia.
- Gera o arquivo `dados/historico_TIMESTAMP.txt` com a evolução dos grupos.
- Retorna um JSON com as métricas de processamento e a situação (`Conectada` ou `Inviável`).

### 2. Consultar conectividade

**Método:** `POST /consultar-conectividade`

Permite verificar se dois municípios estão na mesma rede, considerando as conexões selecionadas na última execução.

Exemplo de corpo:

```json
{
  "origem": 1,
  "destino": 50
}
```

## Detalhes técnicos

### Algoritmo de Kruskal

O sistema ordena todas as arestas em ordem crescente de custo, com complexidade `O(M log M)`. Em seguida, itera sobre elas, adicionando à rede apenas as conexões que unem municípios de grupos diferentes. Isso garante o menor custo total e previne ciclos.

### Union-Find com otimizações

Para gerenciar os grupos de municípios de forma eficiente, foi implementada uma estrutura própria de Union-Find com duas otimizações:

- **Compressão de Caminho:** achata a estrutura para que consultas futuras ocorram em tempo quase constante, através do apontamento de todos os membros de um grupo para uma mesma raiz.
- **União de Rank:** o grupo menor sempre é absorvido pelo maior grupo.

## Avaliação experimental

Os testes automatizados utilizam o arquivo `tests/configuracoes.json` para definir os cenários (A, B, C e D). Você pode adicionar ou editar cenários sem alterar o código-fonte.

Exemplo de conteúdo do JSON:

```json
[
    { "nome": "A", "arquivo": "dados/rede_A.txt", "descricao": "Pequena Rede", "esperado_conectado": true },
    { "nome": "D", "arquivo": "dados/rede_D_Desconectada.txt", "descricao": "Rede Inviável", "esperado_conectado": false }
]
```

Para rodar a avaliação completa e ver os tempos/memória no terminal, execute:

```powershell
uv run pytest tests/test_experimento.py -s
```

O teste medirá o uso de memória com `tracemalloc`, o tempo de processamento de cada cenário e gerará uma tabela comparativa em `tests/resultados_experimento_TIMESTAMP.txt`.

Exemplo:
| Cenário | Situação | Nós | Conexões Lidas | Selecionadas | Descartadas | Custo Total | Tempo (s) | Memória (MB) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | CONECTADA | 100 | 500 | 99 | 401 | 12715 | 0.0041 | 0.23 |
| B | CONECTADA | 5000 | 25000 | 4999 | 20001 | 601009 | 0.1948 | 5.04 |
| C | CONECTADA | 50000 | 250000 | 49999 | 200001 | 5994166 | 2.1050 | 50.37 |
| D | INVIÁVEL | 10 | 4 | 4 | 0 | N/A | 0.0234 | 0.09 |

## Arquivos gerados

Todos os artefatos são gerados com um timestamp para não sobrescrever execuções anteriores:

- `dados/saida_TIMESTAMP.txt` — relatório visual com a lista de conexões escolhidas, custo total e economia;
- `dados/historico_TIMESTAMP.txt` — passo a passo das conexões adicionadas e quantidade de grupos restantes;
- `tests/resultados_experimento_TIMESTAMP.txt` — tabela com o resumo dos cenários avaliados.

## Execução Básica

### 1. Preparação (Obrigatório para ambos os modos)

Antes de tudo, você precisa gerar os arquivos de dados sintéticos (redes A, B, C e D). Execute:

```powershell
uv run python util/gerar_rede.py
```

### 2. Execução Manual (Interativa via Swagger)

Use este modo para explorar a API, testar redes específicas ou ver os relatórios gerados na hora.
Suba o servidor:
```powershell
uv run python run.py
```
Acesse o Swagger em: http://127.0.0.1:8000/docs

Expanda o endpoint POST `/processar-rede`, clique em "Try it out" e passe o caminho de um arquivo (ex: "caminho_arquivo": "dados/rede_A.txt").

Verifique os arquivos `dados/saida_TIMESTAMP.txt` e `dados/historico_TIMESTAMP.txt` gerados na sua pasta.

Para testar a conectividade entre dois municípios, use o endpoint POST `/consultar-conectividade` passando dois IDs de municípios.

### 3. Execução Automatizada (Avaliação Experimental)
Use este modo para rodar a bateria de testes que avalia os cenários do enunciado (A, B, C e a rede inviável), coletando tempo e memória, e gerando a tabela final para o relatório.

Nota: Você não precisa do servidor rodando (run.py) para executar os testes, pois o pytest inicia a API em memória automaticamente.

Execute a suíte de testes:

```powershell
    uv run pytest tests/test_experimento.py -s
```

O teste processará todos os cenários definidos no `tests/configuracoes.json` automaticamente. 

Ao final, o relatório comparativo será salvo em `tests/resultados_experimento_TIMESTAMP.txt`.
