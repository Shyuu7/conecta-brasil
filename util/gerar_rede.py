#Script criado por IA Generativa

import random
import shutil
from pathlib import Path

def gerar_rede(nome: str, qtd_municipios: int, qtd_conexoes: int, desconectado: bool = False, salvar_como_rede_padrao: bool = False):
    raiz_projeto = Path(__file__).resolve().parent.parent
    pasta_dados = raiz_projeto / "dados"
    pasta_dados.mkdir(exist_ok=True)
    
    caminho = pasta_dados / f"rede_{nome}.txt"
    
    arestas = []
    
    if not desconectado:
        for i in range(2, qtd_municipios + 1):
            origem = random.randint(1, i - 1)
            destino = i
            custo = random.randint(1, 1000)
            arestas.append((origem, destino, custo))

    while len(arestas) < qtd_conexoes:
        origem = random.randint(1, qtd_municipios)
        destino = random.randint(1, qtd_municipios)
        if origem == destino:
            continue
        custo = random.randint(1, 1000)
        arestas.append((origem, destino, custo))

    random.shuffle(arestas)

    with open(caminho, "w", encoding="utf-8") as f:
        f.write(f"{qtd_municipios} {len(arestas)}\n")
        for origem, destino, custo in arestas:
            f.write(f"{origem} {destino} {custo}\n")
            
    print(f"Gerado: {caminho.name} ({qtd_municipios} municípios, {len(arestas)} conexões)")
    
    # Se for o cenário A, cria uma cópia como "rede.txt" para atender ao nome padrão
    if salvar_como_rede_padrao:
        caminho_padrao = pasta_dados / "rede.txt"
        shutil.copy(caminho, caminho_padrao)
        print(f"Gerado também: {caminho_padrao.name} (cópia do cenário {nome})")

if __name__ == "__main__":
    print("Gerando cenários de teste...")
    
    # Cenário A - Pequena Rede (Também salva como rede.txt padrão)
    gerar_rede("A", 100, 500, salvar_como_rede_padrao=True)
    
    # Cenário B - Rede Regional
    gerar_rede("B", 5000, 25000)
    
    # Cenário C - Rede Nacional
    gerar_rede("C", 50000, 250000)
    
    # Cenário D - Rede Desconectada
    gerar_rede("D_Desconectada", 10, 4, desconectado=True)
    
    print("\nTodos os cenários foram gerados na pasta dados/!")
    print("Use 'dados/rede.txt' para o teste padrão ou 'dados/rede_C.txt' para o teste de estresse.")