"""Construção grafo de fluxo de controle"""
import ir
from backend_api import REGISTERS, CFG, BasicBlock, Liveness

# Classes desvio condicional
BRANCHES = (ir.Beq, ir.Bne, ir.Blt, ir.Bge, ir.Beqz, ir.Bnez)

# Instrução que finalizam um bloco
TERMINATORS = (*BRANCHES, ir.Jump, ir.Return)

def build_cfg(function):
    """
    Divide a função em blocos e conecta os possiveis caminhos de execução
    """
    instructions = function.instructions
    size = len(instructions)    # Numero de instruções
    if size == 0:
        return CFG(function, {}, None)  # Se for vazio, ja retorna

    leaders = {0}   # Leaders = indice da primeira instrução do bloco
    label_positions = {}
    
    #Loop lideres
    for index, ins in enumerate(instructions):
        if isinstance(ins, ir.LabelInstr):
            leaders.add(index)
            label_positions[ins.label] = index
        if isinstance(ins, TERMINATORS) and index + 1 < size:   # Se a instrução atual encerra um bloco, marca a proxima instrução como lider
            leaders.add(index+1)
    
    starts = sorted(leaders)
    blocks = {
        start: BasicBlock(start, stop)
        for start, stop in zip(starts, starts[1:] + [size])
    }

    for block in blocks.values():
        last = instructions[block.stop-1]
        if isinstance(last, (*BRANCHES, ir.Jump)):
            block.successors.add(label_positions[last.target])
        if block.stop < size and not isinstance(last, (ir.Jump, ir.Return)):
            block.successors.add(block.stop)
        for successor in block.successors:
            blocks[successor].predecessors.add(block.start) # Para cada sucessor, registra a relação inversa

    
    return CFG(function, blocks, 0)

    