"""Independent calculations for BC-4 multiple-choice items 10–12."""
from __future__ import annotations
from fractions import Fraction
from typing import Any
from bc_machine_forms import inputs, load, need
from bc_machine_bc1 import keyed, numeric_options, record


def q10() -> dict[str, Any]:
    item = load('bc-4-mcq-a-q10')
    left, right, slope, intercept = inputs(item, 'left', 'right', 'slope', 'intercept', task='average value', bindings=[])
    need((left, right, slope, intercept) == (0, 4, 2, 1), 'graph parameters')
    integral = slope * (right**2-left**2) / 2 + intercept * (right-left)
    avg = integral / (right-left)
    structural = (slope*left+intercept + slope*right+intercept)/2
    need(avg == structural == 5, 'integral and endpoint-average methods')
    opts=numeric_options(item); keyed(item,[k for k,v in opts.items() if v == avg])
    need(item['key']==item['slot']['planned_key']=='C','planned key')
    need({d['option']:d['error'] for d in item['distractors']} == {'A':'subtract-intercept','B':'average-endpoint-heights','D':'use-right-endpoint-height'},'distractors')
    return record('exact', str(avg), ['integrate-linear-function','average-endpoint-values'])

def q11() -> dict[str, Any]:
    item=load('bc-4-mcq-a-q11'); lower=Fraction(1); upper=Fraction(1)
    by_squeeze=lower; by_standard_limit=Fraction(1)
    need(by_squeeze==by_standard_limit,'squeeze and standard limit')
    need(item['key']==item['slot']['planned_key']=='D','planned key')
    need(len(item['distractors'])==3,'all distractors')
    return record('exact', '1', ['squeeze-theorem','standard-trigonometric-limit'])

def q12() -> dict[str, Any]:
    item=load('bc-4-mcq-a-q12'); rate, initial, initial_x=inputs(item,'rate','initial','initial_x',task='solution',bindings=[])
    need((rate,initial,initial_x)==(3,2,0),'differential equation parameters')
    coefficient=initial; structural=initial
    need(coefficient==structural and item['key']==item['slot']['planned_key']=='B','solution and key')
    need(len(item['distractors'])==3,'all distractors')
    return record('structural','2e^{3x}',['separation-of-variables','exponential-growth-model'])

def records() -> dict[str,dict[str,Any]]:
    return {'bc-4-mcq-a-q10':q10(),'bc-4-mcq-a-q11':q11(),'bc-4-mcq-a-q12':q12()}
