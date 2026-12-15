from budget_ipm import bound
from m2 import *
for name,rows in [('RFeR_blocks',block_rows(manuscript())),('RFeR_whole',manuscript()),('IT_strict_extra',list(read('IT')))]:
    print(bound(rows,tag=name,storedual=True))

