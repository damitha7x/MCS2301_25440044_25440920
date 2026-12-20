# Integer division rounds toward zero
# expect ast: (/ (neg 7) 2)
# expect check: OK
# expect static: -3
# expect dynamic: -3
-7 / 2
