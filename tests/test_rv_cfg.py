import unittest

import ir
from backend_api import BasicBlock, CFG
from rv_cfg import build_cfg


class TestCFG(unittest.TestCase):
    def test_empty_function(self):
        fn = ir.FunctionIR(object())
        self.assertEqual(build_cfg(fn), CFG(fn, {}, None))

    def test_forward_jump_and_unreachable_return(self):
        owner = object()
        label = ir.Label(owner, 9)
        fn = ir.FunctionIR(owner, [
            ir.Jump(label), ir.Return(None), ir.LabelInstr(label), ir.Return(None),
        ])
        self.assertEqual(build_cfg(fn), CFG(fn, {
            0: BasicBlock(0, 1, successors={2}),
            1: BasicBlock(1, 2),
            2: BasicBlock(2, 4, predecessors={0}),
        }, 0))

    def test_conditional_loop_and_fallthrough(self):
        owner = object()
        label = ir.Label(owner, 7)
        v = ir.VReg(owner, 0)
        for branch in (ir.Beq(v, v, label), ir.Bne(v, v, label),
                       ir.Blt(v, v, label), ir.Bge(v, v, label),
                       ir.Beqz(v, label), ir.Bnez(v, label)):
            with self.subTest(branch=branch):
                fn = ir.FunctionIR(owner, [ir.LabelInstr(label), branch, ir.Return(v)])
                self.assertEqual(build_cfg(fn).blocks, {
                    0: BasicBlock(0, 2, predecessors={0}, successors={0, 2}),
                    2: BasicBlock(2, 3, predecessors={0}),
                })

    def test_consecutive_labels_and_shared_target(self):
        owner = object()
        v = ir.VReg(owner, 0)
        a, b = ir.Label(owner, 8), ir.Label(owner, 9)
        fn = ir.FunctionIR(owner, [
            ir.Call(v, owner, []), ir.PrintInt(v), ir.Bnez(v, a),
            ir.LabelInstr(a), ir.LabelInstr(b), ir.Bnez(v, a),
        ])
        self.assertEqual(build_cfg(fn).blocks, {
            0: BasicBlock(0, 3, successors={3}),
            3: BasicBlock(3, 4, predecessors={0, 4}, successors={4}),
            4: BasicBlock(4, 6, predecessors={3}, successors={3}),
        })
