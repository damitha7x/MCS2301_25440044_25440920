# Right-associative ^ and unary minus
# expect ast: (- (neg (^ 2 (^ 3 2))) (neg 1))
# expect check: OK
# expect static: -511
# expect dynamic: -511
-2 ^ 3 ^ 2 - -1
