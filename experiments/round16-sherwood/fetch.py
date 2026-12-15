"""Fetch and hash only public research sources when called with --fetch."""
from yale import main
from ava import tx
if __name__=='__main__':
 for s in ('ZL','IT','VT','RF'):tx(s)
 main()
