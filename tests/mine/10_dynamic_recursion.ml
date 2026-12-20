# The inner f calls the outer f (static) or itself forever (dynamic)
# expect check: OK
# expect static: 1
# expect dynamic: RUNTIME ERROR
let fun f(n) = n in
let fun f(n) = f(n) in
f(1)
