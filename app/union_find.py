class UnionFind:
    def __init__(self, quantidade_municipios: int):
        #o array parent guarda o líder de cada grupo
        self.parent = list(range(quantidade_municipios + 1))
        
        #rank guarda a altura da árvore
        self.rank = [0] * (quantidade_municipios + 1)
        
        #grupos isolados
        self.quantidade_grupos = quantidade_municipios

    def find(self, municipio: int) -> int:
       #busca o líder do grupo do município em questão
        if self.parent[municipio] != municipio:
            self.parent[municipio] = self.find(self.parent[municipio])
        return self.parent[municipio]

    def union(self, municipio_a: int, municipio_b: int) -> bool:
        raiz_a = self.find(municipio_a)
        raiz_b = self.find(municipio_b)

        #se o líder é o mesmo, já estão no mesmo grupo
        if raiz_a == raiz_b:
            return False

        #grupo menor é absorvido pelo maior
        if self.rank[raiz_a] < self.rank[raiz_b]:
            self.parent[raiz_a] = raiz_b
        elif self.rank[raiz_a] > self.rank[raiz_b]:
            self.parent[raiz_b] = raiz_a
        else:
            #se forem iguais, tanto faz
            self.parent[raiz_b] = raiz_a
            self.rank[raiz_a] += 1

        #grupos isolados diminui após união
        self.quantidade_grupos -= 1
        return True

    def obter_grupos_isolados(self) -> dict:
        #dictionário com o líder sendo a chave e os membros do grupo são o valor
        grupos = {}
        for municipio in range(1, len(self.parent)):
            raiz = self.find(municipio)
            if raiz not in grupos:
                grupos[raiz] = []
            grupos[raiz].append(municipio)
        return grupos