"""Análise de vivacidade dos registradores virtuais."""
import ir
from backend_api import REGISTERS, CFG, BasicBlock, InstructionLiveness, Liveness


def solve_liveness(cfg):
    """Calcule os registradores vivos na entrada e na saída de cada bloco."""
    uses = {}
    defs = {}
    for start, block in cfg.blocks.items():
        uses[start] = set()
        defs[start] = set()
        for i in range(start, block.stop):
            ins = cfg.function.instructions[i]
            uses[start].update(ir.uses(ins) - defs[start])  # att uses para ler o antigo valor
            defs[start].update(ir.defs(ins))

    live_in = {start: set() for start in cfg.blocks}
    live_out = {start: set() for start in cfg.blocks}
    change = True


    while change:
        change = False
        for start in reversed(cfg.blocks):  # Baixo -> Cima
            new_out = set()     # Saida bloco atual
            for successor in cfg.blocks[start].successors:
                new_out.update(live_in[successor])  # live_out <- live in sucessor

            new_in = uses[start] | (new_out - defs[start]) 

            if new_in != live_in[start] or new_out != live_out[start]:  # verificação se atualizou algo
                live_in[start] = new_in
                live_out[start] = new_out
                change = True
                
    return Liveness(live_in, live_out)


def solve_instruction_liveness(cfg, liveness):
    """Retorna os conjuntos antes e depois de cada instrução."""
    before = {}
    after = {}
    for block in cfg.blocks.values():
        live = liveness.live_out[block.start]
        for i in range(block.stop - 1, block.start - 1, -1):    # Percorre o bloco em ordem decrescente
            ins = cfg.function.instructions[i]
            after[i] = live.copy()
            live = ir.uses(ins) | (live - ir.defs(ins))
            before[i] = live
    return InstructionLiveness(before, after)
