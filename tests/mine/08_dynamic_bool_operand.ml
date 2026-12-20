# Dynamic scoping: x is a bool when f runs
# expect check: OK
# expect static: 2
# expect dynamic: RUNTIME ERROR
let x = 1 in
let fun f(n) = n + x in
let x = true in
f(1)
