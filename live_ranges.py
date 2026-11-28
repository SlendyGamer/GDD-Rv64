"""Construa os LRs globais da função. Consulte ENUNCIADO.pdf."""
import ir

def build_live_ranges(cfg, points):
    vizinhos = {}


    for i, ins in enumerate(cfg.function.instructions):
        definidos = ir.defs(ins)
        antes = points.before[i]
        depois = points.after[i]

        # Cada valor vivo na entrada tem um ponto antes da instrução
        for v in antes:
            vizinhos[i, "before", v] = set()
        
        # Toda definição precisa de um ponto depois
        for v in depois | definidos:
            vizinhos[i, "after", v] = set()
        
        # Liga as duas fases quando o mesmo valor atravessa
        for v in (antes & depois) - definidos:
            origem = (i, "before", v)
            destino = (i, "after", v)
            vizinhos[origem].add(destino)
            vizinhos[destino].add(origem)
        
    for bloco in cfg.blocks.values():
        last = bloco.stop - 1

        for i in range(bloco.start, bloco.stop):
            if i == last:
                sucessores = bloco.successors
            else:
                sucessores = (i + 1,)

            for j in sucessores:
                for v in points.after[i] & points.before[j]:
                    origem = (i, "after", v)
                    destino = (j, "before", v)
                    vizinhos[origem].add(destino)
                    vizinhos[destino].add(origem)
    
    ranges = {}
    next_id = 0

    for ponto in vizinhos:
        if ponto in ranges:
            continue
        
        # Cada componente conexo recebe um LR
        lr = ir.VReg(cfg.function.function, next_id)
        next_id += 1
        ranges[ponto] = lr
        pilha = [ponto]

        while pilha:
            atual = pilha.pop()
            for vizinho in vizinhos[atual]:
                if vizinho not in ranges:
                    ranges[vizinho] = lr
                    pilha.append(vizinho)
    
    return ranges