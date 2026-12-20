# <= on integers, != on integers and booleans
# expect ast: (and (<= 3 3) (!= (!= 4 5) false))
# expect check: OK
# expect static: true
# expect dynamic: true
3 <= 3 and (4 != 5) != false
