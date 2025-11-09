# ✅ MyLang Full Interpreter
# Features:
# variables, arrays, strings
# functions + return
# if / else
# while, for
# builtins: push, pop, length, clear, contains, sum, max, min, abs, rand, sqrt, toInt, toString
# + ✅ isPrime
# + ✅ sort
# input/print

import re, sys, math, random

# ---------- Exceptions ----------
class ReturnException(Exception):
    def __init__(self, value): self.value = value

# ---------- Builtins ----------
def builtin_push(arr, val): arr.append(val)
def builtin_pop(arr): return arr.pop() if arr else None
def builtin_length(x): return len(x)
def builtin_clear(arr): arr.clear()
def builtin_contains(arr, x): return x in arr
def builtin_sum(arr): return sum(arr)
def builtin_max(arr): return max(arr)
def builtin_min(arr): return min(arr)
def builtin_abs(x): return abs(x)
def builtin_rand(a,b): return random.randint(a,b)
def builtin_sqrt(x): return math.sqrt(x)
def builtin_toInt(x): return int(x)
def builtin_toString(x): return str(x)
def builtin_input(prompt=""): return input(str(prompt))

# ✅ Added Built-ins
def builtin_isPrime(n):
    if n < 2: return False
    for i in range(2, int(n**0.5)+1):
        if n % i == 0: return False
    return True

def builtin_sort(arr):
    return sorted(arr)

BUILTINS = {
    "push": builtin_push, "pop": builtin_pop, "length": builtin_length,
    "clear": builtin_clear, "contains": builtin_contains,
    "sum": builtin_sum, "max": builtin_max, "min": builtin_min,
    "abs": builtin_abs, "rand": builtin_rand, "sqrt": builtin_sqrt,
    "toInt": builtin_toInt, "toString": builtin_toString,
    "input": builtin_input,
    # ✅ New builtins
    "isPrime": builtin_isPrime,
    "sort": builtin_sort
}

# ---------- Expression Eval ----------
def eval_expr(expr, vars):
    expr = expr.strip()
    if expr == "": return None

    # function call: name(a,b)
    m = re.match(r"^([A-Za-z_]\w*)\((.*)\)$", expr)
    if m:
        name, args_str = m.group(1), m.group(2)
        args, cur, depth, s = [], "", 0, False
        for c in args_str:
            if c in "\"'" and not s: s, q = True, c; cur+=c
            elif s and c == q: s=False; cur+=c
            elif s: cur+=c
            elif c in "([{": depth+=1; cur+=c
            elif c in ")]}": depth-=1; cur+=c
            elif c=="," and depth==0: args.append(cur.strip()); cur=""
            else: cur+=c
        if cur: args.append(cur.strip())
        args=[eval_expr(a, vars) for a in args]

        if name in BUILTINS: return BUILTINS[name](*args)
        funcs = vars.get("__funcs__", {})
        if name in funcs:
            params, block = funcs[name]
            local = {k:v for k,v in vars.items() if k!="__funcs__"}
            for p,val in zip(params,args): local[p]=val
            local["__funcs__"]=funcs
            try: run_program("\n".join(block), local)
            except ReturnException as r: return r.value
            return None
        raise Exception(f"Unknown function: {name}")

    try: return eval(expr, {}, vars)
    except: return vars.get(expr, None)

# ---------- Block Collect ----------
def collect_block(lines, i):
    block = []
    while i<len(lines) and (lines[i].startswith("    ") or not lines[i].strip()):
        if lines[i].startswith("    "): block.append(lines[i][4:])
        i+=1
    return block,i

def collect_brace_block(lines,i):
    block,depth=[],1
    while i<len(lines):
        line=lines[i]
        if "{" in line: depth+=line.count("{")
        if "}" in line:
            depth-=line.count("}")
            if depth<=0: return block, i+1
        block.append(line); i+=1
    return block,i

# ---------- Interpreter ----------
def run_program(code, vars=None):
    if vars is None: vars={}
    vars.setdefault("__funcs__",{})

    lines=code.splitlines(); i=0
    while i<len(lines):
        raw, line = lines[i], lines[i].strip()

        if not line or line.startswith("#"):
            i+=1; continue

        # function
        if line.startswith("func "):
            m=re.match(r"func\s+([A-Za-z_]\w*)\((.*?)\)\s*(\{|:)?",line)
            name,params=m.group(1),[a.strip() for a in m.group(2).split(",") if a.strip()]
            block,i=(collect_brace_block(lines,i+1) if line.endswith("{") else collect_block(lines,i+1))
            vars["__funcs__"][name]=(params,block); continue

        # return
        if line.startswith("return "):
            raise ReturnException(eval_expr(line[7:],vars))

        # print
        if line.startswith("print "):
            print(eval_expr(line[6:],vars)); i+=1; continue

        # if
        if line.startswith("if "):
            cond=line[3:].rstrip(":").rstrip("{").strip()
            block,i=(collect_brace_block(lines,i+1) if line.endswith("{") else collect_block(lines,i+1))
            else_block=None
            if i<len(lines) and lines[i].strip().startswith("else"):
                else_block,i=(collect_brace_block(lines,i+1) if lines[i].strip().endswith("{") else collect_block(lines,i+1))
            run_program("\n".join(block if eval_expr(cond,vars) else else_block or []),vars)
            continue

        # while
        if line.startswith("while "):
            cond=line[6:].rstrip(":").rstrip("{").strip()
            block,j=(collect_brace_block(lines,i+1) if line.endswith("{") else collect_block(lines,i+1))
            while eval_expr(cond,vars): run_program("\n".join(block),vars)
            i=j; continue

        # for
        if line.startswith("for "):
            rest=line[4:].rstrip("{").rstrip(":").strip()
            var,expr=[p.strip() for p in rest.split(" in ",1)]
            block,j=(collect_brace_block(lines,i+1) if line.endswith("{") else collect_block(lines,i+1))
            if " to " in expr:
                a,b=[eval_expr(x,vars) for x in expr.split(" to ")]
                for v in range(a,b+1): vars[var]=v; run_program("\n".join(block),vars)
            else:
                for v in eval_expr(expr,vars): vars[var]=v; run_program("\n".join(block),vars)
            i=j; continue

        # assignment
        if "=" in line:
            var,e=line.split("=",1); var=var.strip(); e=e.strip()
            if "[" in var and var.endswith("]"):
                name=var[:var.index("[")]; idx=eval_expr(var[var.index("[")+1:-1],vars)
                vars[name][idx]=eval_expr(e,vars)
            else: vars[var]=eval_expr(e,vars)
            i+=1; continue

        try: eval_expr(line,vars)
        except: print(f"Error on line {i+1}: {line}")
        i+=1

# ---------- Run file ----------
if __name__=="__main__":
    file=sys.argv[1] if len(sys.argv)>1 else "program.mylang"
    run_program(open(file).read())
