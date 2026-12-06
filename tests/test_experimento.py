from datetime import datetime
import os
import json
import pytest
import tracemalloc
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def carregar_cenarios():
    caminho_json = "tests/configuracoes.json"
    if os.path.exists(caminho_json):
        with open(caminho_json, "r", encoding="utf-8") as f:
            return json.load(f)
            
    #fallback
    return [
        {"nome": "A", "arquivo": "dados/rede_A.txt", "descricao": "Pequena Rede", "esperado_conectado": True},
        {"nome": "B", "arquivo": "dados/rede_B.txt", "descricao": "Rede Regional", "esperado_conectado": True},
        {"nome": "C", "arquivo": "dados/rede_C.txt", "descricao": "Rede Nacional", "esperado_conectado": True},
        {"nome": "D", "arquivo": "dados/rede_D_Desconectada.txt", "descricao": "Rede Inviável", "esperado_conectado": False}
    ]

def test_avaliacao_experimental():
    cenarios = carregar_cenarios()
    
    for cenario in cenarios:
        if not os.path.exists(cenario["arquivo"]):
            pytest.fail(f"Arquivo {cenario['arquivo']} não encontrado. Rode o gerador primeiro.")

    resultados = []
    
    print("\n" + "="*100)
    print("INICIANDO AVALIAÇÃO EXPERIMENTAL - CONECTA BRASIL")
    print("="*100)

    for cenario in cenarios:
        print(f"\nProcessando {cenario['descricao']} ({cenario['nome']})...")
        
        tracemalloc.start()
        resp = client.post("/processar-rede", json={"caminho_arquivo": cenario["arquivo"]})
        _, pico_memoria = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        assert resp.status_code == 200, f"Falha ao processar {cenario['nome']}"
        dados = resp.json()
        
        if cenario["esperado_conectado"]:
            assert dados["situacao"] == "REDE COMPLETAMENTE CONECTADA", f"A rede {cenario['nome']} deveria ser conectada."
            
            resp_conect = client.post("/consultar-conectividade", json={"origem": 1, "destino": 2})
            assert resp_conect.status_code == 200
            assert resp_conect.json()["conectados"] is True, "Erro na consulta de conectividade."
            
            with open(cenario["arquivo"], "r") as f:
                total_arestas_lidas = int(f.readline().strip().split()[1])
                
            descartadas = total_arestas_lidas - dados["conexoes_selecionadas"]
            custo = dados["custo_total"]
            situacao = "CONECTADA"
        else:
            assert dados["situacao"] == "PROJETO INVIÁVEL - REDE DESCONECTADA", "O sistema não detectou a rede desconectada!"
            assert len(dados["grupos_isolados"]) > 0, "O sistema deveria listar os grupos isolados."
            
            with open(cenario["arquivo"], "r") as f:
                total_arestas_lidas = int(f.readline().strip().split()[1])
                
            descartadas = total_arestas_lidas - dados["conexoes_selecionadas"]
            custo = "N/A"
            situacao = "INVIÁVEL"
            
        resultados.append({
            "Cenário": cenario["nome"],
            "Situação": situacao,
            "Nós": dados["total_municipios"],
            "Conexões Lidas": total_arestas_lidas,
            "Selecionadas": dados["conexoes_selecionadas"],
            "Descartadas": descartadas,
            "Custo Total": custo,
            "Tempo (s)": f"{dados['tempo_processamento_segundos']:.4f}",
            "Memória (MB)": f"{pico_memoria / (1024*1024):.2f}"
        })
        
        if cenario["esperado_conectado"]:
            print(f"Tempo: {dados['tempo_processamento_segundos']:.4f}s | Custo: {custo} | Descartadas: {descartadas}")
        else:
            print(f"Tempo: {dados['tempo_processamento_segundos']:.4f}s | Inviável | Grupos isolados: {len(dados['grupos_isolados'])}")

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
    caminho_resultados = f"tests/resultados_experimento_{timestamp}.txt"
    
    with open(caminho_resultados, "w", encoding="utf-8") as f:
        f.write("="*150 + "\n")
        f.write(f"TABELA COMPARATIVA - CONECTA BRASIL ({timestamp})\n")
        f.write("="*150 + "\n\n")
        
        cabecalho = list(resultados[0].keys())
        f.write(" | ".join([f"{c:<15}" for c in cabecalho]) + "\n")
        f.write("-" * 150 + "\n")
        
        for linha in resultados:
            valores = [str(linha[c]) for c in cabecalho]
            f.write(" | ".join([f"{v:<15}" for v in valores]) + "\n")
            
        f.write("="*150 + "\n")
    
    print("\n" + "="*100)
    print(f"TABELA FINAL GERADA EM {caminho_resultados}")
    print("="*100)

if __name__ == "__main__":
    test_avaliacao_experimental()