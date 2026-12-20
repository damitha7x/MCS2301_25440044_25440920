# Dynamic scoping: g is an int when f runs
# expect check: OK
# expect static: 1
# expect dynamic: RUNTIME ERROR
let fun g(n) = n in
let fun f(n) = g(n) in
let g = 5 in
f(1)
