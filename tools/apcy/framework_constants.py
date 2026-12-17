"""Course-structure counts asserted by `apcy framework check`. This is the only place they live."""

UNITS = 5
TOPICS = 24
LOS = 79
EKS = 335
SKILLS = 16

TOPICS_PER_UNIT = (5, 4, 5, 4, 6)
LOS_PER_UNIT = (13, 15, 16, 16, 19)
EKS_PER_UNIT = (40, 76, 68, 71, 80)

assert sum(TOPICS_PER_UNIT) == TOPICS
assert sum(LOS_PER_UNIT) == LOS
assert sum(EKS_PER_UNIT) == EKS
