"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness

def _simplify(graph, k, trace):
    grau = {no: len(vizinhos) for no, vizinhos in graph.items()}
    resto = set(graph)
    pilha = []
    while resto:
        ativos = [no for no in graph if no in resto]
        low = [no for no in ativos if grau[no] < k]
        potential = not low
        if low:
            no = low[0]
        else:
            no = max(ativos, key=lambda n: grau[n])
        pilha.append(no)
        resto.remove(no)
        if trace is not None:
            trace.append((no, potential))
        for vizinho in graph[no]:
            if vizinho in resto:
                grau[vizinho] -= 1
    return pilha


def allocate(graph, registers=REGISTERS, *, trace=None):
    pilha = _simplify(graph, len(registers), trace)
    cores = {}
    for no in reversed(pilha):
        ocupadas = {cores[v] for v in graph[no] if cores.get(v) is not None}
        cores[no] = next((r for r in registers if r not in ocupadas), None)
    return {no: cores[no] for no in graph}
