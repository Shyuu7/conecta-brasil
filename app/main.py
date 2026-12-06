import time
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, HTTPException

from app.schemas import RequisicaoRede, RequisicaoConectividade
from app.kruskal import executar_kruskal

app = FastAPI(title="Conecta Brasil")

@app.post("/processar-rede")
def processar_rede(req: RequisicaoRede):
    global ultima_uf, ultimo_resultado
    
    caminho = Path(req.caminho_arquivo)
    if not caminho.exists():
        raise HTTPException(status_code=404, detail="Arquivo rede.txt não encontrado.")
    
    inicio = time.perf_counter()
    
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
    caminho_saida = f"dados/saida_{timestamp}.txt"
    caminho_historico = f"dados/historico_{timestamp}.txt"
    
    conexoes = []
    custo_todas_conexoes = 0
    qtd_municipios = 0
    qtd_conexoes_lidas = 0
    
    with open(caminho, "r", encoding="utf-8") as arquivo:
        primeira_linha = arquivo.readline().strip().split()
        if len(primeira_linha) != 2:
            raise HTTPException(status_code=400, detail="Formato inválido na primeira linha.")
            
        qtd_municipios = int(primeira_linha[0])
        
        for linha in arquivo:
            partes = linha.strip().split()
            if len(partes) != 3:
                continue
                
            origem = int(partes[0])
            destino = int(partes[1])
            custo = int(partes[2])
            
            #ignora arestas para a própria origem
            if origem == destino:
                continue
                
            custo_todas_conexoes += custo
            conexoes.append((custo, origem, destino))
            qtd_conexoes_lidas += 1
            
    resultado = executar_kruskal(qtd_municipios, conexoes)
    
    ultima_uf = resultado["uf"]
    ultimo_resultado = resultado
    
    tempo_total = time.perf_counter() - inicio
    
    custo_total = resultado["custo_total"]
    economia = custo_todas_conexoes - custo_total
    economia_percentual = (economia / custo_todas_conexoes * 100) if custo_todas_conexoes > 0 else 0
    
    with open(caminho_saida, "w", encoding="utf-8") as f:
        f.write("=== CONECTA BRASIL ===\n\n")
        f.write(f"Municípios analisados: {qtd_municipios}\n")
        f.write(f"Conexões disponíveis: {qtd_conexoes_lidas}\n\n")
        f.write("Conexões selecionadas:\n\n")
        
        for c in resultado["conexoes_selecionadas"]:
            f.write(f"{c[1]} - {c[2]} | Custo: {c[0]}\n")
            
        f.write("\n----------------------------\n\n")
        f.write(f"Total de conexões: {len(resultado['conexoes_selecionadas'])}\n")
        f.write(f"Custo total: {custo_total}\n\n")
        f.write(f"Custo de todas as conexões: {custo_todas_conexoes}\n")
        f.write(f"Economia obtida: {economia}\n")
        f.write(f"Economia percentual: {economia_percentual:.2f}%\n\n")
        f.write(f"Situação: {resultado['situacao']}\n")
        
        #se for inviável, lista os grupos isolados
        if resultado["situacao"] == "PROJETO INVIÁVEL - REDE DESCONECTADA":
            f.write("\nGrupos Isolados:\n")
            for i, (lider, cidades) in enumerate(resultado["grupos_isolados"].items(), 1):
                f.write(f"Grupo {i}: {cidades}\n")

    with open(caminho_historico, "w", encoding="utf-8") as f:
        for h in resultado["historico"]:
            f.write(f"Conexão: {h['origem']} - {h['destino']}\n")
            f.write(f"Custo: {h['custo']}\n")
            f.write(f"Grupos independentes restantes: {h['grupos_restantes']}\n\n")

    return {
        "status": "sucesso",
        "tempo_processamento_segundos": round(tempo_total, 4),
        "situacao": resultado["situacao"],
        "total_municipios": qtd_municipios,
        "conexoes_selecionadas": len(resultado["conexoes_selecionadas"]),
        "custo_total": custo_total,
        "custo_todas_conexoes": custo_todas_conexoes,
        "economia": economia,
        "economia_percentual": round(economia_percentual, 2),
        "arquivo_saida": caminho_saida,
        "arquivo_historico": caminho_historico,
        "grupos_isolados": resultado["grupos_isolados"] if resultado["situacao"] != "REDE COMPLETAMENTE CONECTADA" else None
    }


@app.post("/consultar-conectividade")
def consultar_conectividade(req: RequisicaoConectividade):
    global ultima_uf
    
    if not ultima_uf:
        raise HTTPException(status_code=400, detail="Nenhuma rede processada ainda. Rode /processar-rede primeiro.")
        
    if req.origem > len(ultima_uf.parent) - 1 or req.destino > len(ultima_uf.parent) - 1:
        raise HTTPException(status_code=400, detail="Município fora do limite da rede.")
        
    inicio = time.perf_counter()
    
    #se o líder é o mesmo, já estão conectados
    conectados = ultima_uf.find(req.origem) == ultima_uf.find(req.destino)
    
    tempo_total = time.perf_counter() - inicio
    
    return {
        "origem": req.origem,
        "destino": req.destino,
        "conectados": conectados,
        "tempo_consulta_segundos": round(tempo_total, 6)
    }