"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
import ir

def build_interference(cfg, points, ranges):
    graph = {lr: set() for lr in ranges.values()}

    def connect(a, b):
        if a is not b:
            graph[a].add(b)
            graph[b].add(a)
            
    if cfg.entry is not None:
        entry_lrs = [
            ranges[cfg.entry, "before", v]
            for v in points.before.get(cfg.entry, set())
        ]
        for i in range(len(entry_lrs)):
            for j in range(i+1, len(entry_lrs)):
                connect(entry_lrs[i],entry_lrs[j])
    
    for i, ins in enumerate(cfg.function.instructions):
        defined = ir.defs(ins)
        if not defined:
            continue
        
        exclude = set()
        if isinstance(ins, ir.Move):
            key = (i, "before", ins.src)
            if key in ranges:
                exclude.add(ranges[key])
                
        for v in defined:
            def_lr = ranges[i, "after", v]
            for live_v in points.after.get(i, set()):
                other = ranges[i, "after", live_v]
                if other is def_lr or other in exclude:
                    continue
                connect(def_lr, other)
                
    return graph
        