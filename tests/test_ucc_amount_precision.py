"""Exact supplied-field arithmetic, not model, source-truth or approval proof."""
from decimal import localcontext, ROUND_DOWN, ROUND_UP, ROUND_HALF_EVEN
from fractions import Fraction

import unittest
from itertools import product

from triadicbrain.assurance.ucc_plan import execute_plan


def comparison(left, right, tolerance):
    plan = {'schema_id': 'control-anchor.ucc-plan.v1', 'plan_id': 'EXACT-AMOUNT',
            'version': 1, 'steps': [{'id': 'AMOUNT', 'title': 'Compare supplied amounts',
            'kind': 'executable', 'phase': 'result', 'operation': 'compare_amounts',
            'arguments': {'left': '/source/left', 'right': '/source/right',
                          'tolerance': tolerance}}]}
    return execute_plan(plan, {'source': {'left': left, 'right': right}}, phase='result')[0]


CASES = [
    ('10000000000000000000000000000.1', '0', '10000000000000000000000000000'),
    ('0', '10000000000000000000000000000.1', '10000000000000000000000000000'),
    ('99999999999999999999999999999.9', '0', '99999999999999999999999999999.9'),
    ('999999999999999999999999999999.999999999999',
     '-999999999999999999999999999999.999999999999', '999999999999999999999999999999'),
    ('1.000000000001', '1', '0.000000000001'),
    ('1.000000000002', '1', '0.000000000001'),
    ('-0.000000000001', '0', '0'),
    ('1', '1', '0'),
]


class AmountPrecisionTests(unittest.TestCase):
    def test_exact_rational_oracle(self):
        for precision, rounding, values in product((6, 28, 96), (ROUND_DOWN, ROUND_UP, ROUND_HALF_EVEN), CASES):
            left, right, tolerance = values
            with self.subTest(precision=precision, rounding=rounding, values=values):
                # Fraction arithmetic is independent of Decimal context and implementation.
                expected = 'PASS' if abs(Fraction(left) - Fraction(right)) <= Fraction(tolerance) else 'FAIL'
                with localcontext() as ambient:
                    ambient.prec = precision
                    ambient.rounding = rounding
                    before_flags = dict(ambient.flags)
                    row = comparison(left, right, tolerance)
                    assert row['result'] == expected
                    assert ambient.prec == precision and ambient.rounding == rounding
                    assert ambient.flags == before_flags
                assert row['human_procedure'] == 'NOT_EXECUTED'
                assert row['observation'] == ('DETERMINISTIC_CHECK_SATISFIED' if expected == 'PASS'
                                              else 'DETERMINISTIC_CHECK_NOT_SATISFIED')



    def test_current_and_default_context_do_not_change_amount_or_total(self):
        from decimal import Context, DefaultContext
        def total(terms, target, tolerance):
            plan = {'schema_id':'control-anchor.ucc-plan.v1','plan_id':'EXACT-TOTAL',
                    'version':1,'steps':[{'id':'TOTAL','title':'Sum supplied amounts',
                    'kind':'executable','phase':'result','operation':'compare_total',
                    'arguments':{'terms':['/source/t'+str(i) for i in range(len(terms))],
                                 'right':'/source/target','tolerance':tolerance}}]}
            source={'t'+str(i):v for i,v in enumerate(terms)}
            source['target']=target
            return execute_plan(plan,{'source':source},phase='result')[0]
        amount_cases=[('20','0','10'),('10','0','10'),('1.000000000001','1','0.000000000001'),
                      ('1.000000000002','1','0.000000000001')]
        total_cases=[(['10','10'],'10','0.01'),(['10','10'],'20.01','0.01'),
                     (['-10','10'],'0','0'),(['999999999999999999999999999999.999999999999']*16,'0','0')]
        def rows():
            return ([comparison(*x) for x in amount_cases],[total(*x) for x in total_cases])
        expected=rows()
        self.assertEqual([r['result'] for r in expected[0]],
                         ['PASS' if abs(Fraction(a)-Fraction(b))<=Fraction(t) else 'FAIL'
                          for a,b,t in amount_cases])
        self.assertEqual([r['result'] for r in expected[1]],
                         ['PASS' if abs(sum(map(Fraction,terms))-Fraction(target))<=Fraction(t) else 'FAIL'
                          for terms,target,t in total_cases])
        self.assertEqual(expected[1][0]['computed_total'],'20')
        self.assertEqual(Fraction(expected[1][-1]['computed_total']),sum(map(Fraction,total_cases[-1][0])))
        fields=('prec','rounding','Emin','Emax','capitals','clamp')
        saved=DefaultContext.copy()
        def signature(c):
            return tuple(getattr(c,n) for n in fields),dict(c.flags),dict(c.traps)
        try:
            for name,value in dict(prec=2,rounding=ROUND_DOWN,Emin=0,Emax=0,capitals=0,clamp=1).items():
                setattr(DefaultContext,name,value)
            DefaultContext.clear_flags()
            DefaultContext.clear_traps()
            default_before=signature(DefaultContext)
            for rounding,trap_all in ((ROUND_DOWN,False),(ROUND_UP,True)):
                with self.subTest(rounding=rounding,trap_all=trap_all):
                    hostile=Context(prec=2,rounding=rounding,Emin=0,Emax=0,capitals=0,clamp=1,flags=[],traps=[])
                    for signal in hostile.traps:hostile.traps[signal]=trap_all
                    with localcontext(hostile) as current:
                        before=signature(current)
                        self.assertEqual(rows(),expected)
                        self.assertEqual(signature(current),before)
                    self.assertEqual(signature(DefaultContext),default_before)
        finally:
            for name in fields:setattr(DefaultContext,name,getattr(saved,name))
            DefaultContext.flags=saved.flags
            DefaultContext.traps=saved.traps

    def test_invalid_input_failure(self):
        for value in (True, "NaN", "Infinity", "1e2", "0.0000000000001"):
            with self.subTest(value=value):
                self.assertEqual(comparison(value, "0", "0")["result"], "FAIL")


if __name__ == "__main__":
    unittest.main()
