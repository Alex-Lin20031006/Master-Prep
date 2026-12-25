def tokenize(source):
    if len(source) > 256:
        raise ValueError("expression too long")
    ts = []
    i = 0
    while i < len(source):
        ch = source[i]
        if ch.isspace():
            i += 1
        elif "0" <= ch <= "9":
            j = i + 1
            while j < len(source) and "0" <= source[j] <= "9":
                j += 1
            if j-i > 9:
                raise ValueError("literal too long")
            ts.append(("int", int(source[i:j])))
            i = j
        elif ch in "+*()":
            ts.append((ch, ch))
            i += 1
        else:
            raise ValueError("invalid character")
        if len(ts) > 128:
            raise ValueError("too many tokens")
    return ts + [("eof", None)]

class Parser:
    def __init__(self, ts):
        self.ts, self.i = ts, 0

    def take(self, kind):
        token = self.ts[self.i]
        if token[0] != kind:
            raise ValueError(f"expected {kind}, got {token[0]}")
        self.i += 1
        return token[1]

    def factor(self, depth):
        if depth > 16:
            raise ValueError("nesting too deep")
        if self.ts[self.i][0] == "int":
            return ("num", self.take("int"))
        self.take("(")
        value = self.expr(depth+1)
        self.take(")")
        return value

    def term(self, depth):
        node = self.factor(depth)
        while self.ts[self.i][0] == "*":
            self.take("*")
            node = ("mul", node, self.factor(depth))
        return node

    def expr(self, depth=0):
        node = self.term(depth)
        while self.ts[self.i][0] == "+":
            self.take("+")
            node = ("add", node, self.term(depth))
        return node

    def parse(self):
        value = self.expr()
        self.take("eof")
        return value

def evaluate(node):
    if node[0] == "num":
        return node[1]
    a, b = evaluate(node[1]), evaluate(node[2])
    if node[0] == "add":
        return a+b
    if node[0] == "mul":
        return a*b
    raise ValueError("unknown AST node")

def fold_constants(node):
    if node[0] == "num":
        return node
    a,b = fold_constants(node[1]),fold_constants(node[2])
    return ("num", evaluate((node[0],a,b)))

if __name__ == "__main__":
    for text, expected in (("2+3*4",14),("(2+3)*4",20),
                           ("2 * (3+4*5)",46),("1+2+3",6),
                           ("0 * 999",0)):
        ast = Parser(tokenize(text)).parse()
        assert evaluate(ast) == expected
        assert fold_constants(ast) == ("num",expected)
        print(text, "=>", ast, "=", expected)
    for invalid in ("", "1+", "1 2", "2**3", "(1+2", "a",
                    "1234567890", "("*18+"1"+")"*18):
        try:
            Parser(tokenize(invalid)).parse()
        except ValueError:
            pass
        else:
            raise AssertionError("accepted invalid expression")
    print("PASS: precedence, AST, folding and malformed inputs")
