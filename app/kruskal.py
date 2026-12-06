from app.union_find import UnionFind

def executar_kruskal(quantidade_municipios: int, conexoes: list[tuple]):
    #ordenar as conexões por custos para o algoritmo funcionar corretamente
    conexoes.sort()
    
    #inicializa a estrutura do Disjoint Set
    uf = UnionFind(quantidade_municipios)
    
    conexoes_selecionadas = []
    historico = []
    custo_total = 0
    
    for custo, origem, destino in conexoes:
        #tenta unir. se uniu, é pq não fez ciclo
        if uf.union(origem, destino):
            conexoes_selecionadas.append((custo, origem, destino))
            custo_total += custo
            
            historico.append({
                "origem": origem,
                "destino": destino,
                "custo": custo,
                "grupos_restantes": uf.quantidade_grupos
            })
            
            #se tudo já foi conectado, podemos parar a execução
            if uf.quantidade_grupos == 1:
                break
                
    if uf.quantidade_grupos == 1:
        situacao = "REDE COMPLETAMENTE CONECTADA"
        grupos_isolados = None
    else:
        situacao = "PROJETO INVIÁVEL - REDE DESCONECTADA"
        grupos_isolados = uf.obter_grupos_isolados()

    return {
        "situacao": situacao,
        "custo_total": custo_total,
        "conexoes_selecionadas": conexoes_selecionadas,
        "historico": historico,
        "grupos_isolados": grupos_isolados,
        "uf": uf
    }