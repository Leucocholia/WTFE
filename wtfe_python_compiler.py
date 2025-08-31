import numpy

uncompiled = open("wtfe.txt", "r")
uncompiled_lines = uncompiled.readlines()
compiled = open(r"wtfe.py", "w+")

def comp_term(term):
    if term.isnumeric():
        return int(term)
    elif term[0] == "\"":
        return f"\"{term[1:]}\""
    elif term[0] == "#":
        return f"bag[funs.index(\"{term[1:]}\")]"
    else:
        return term

def comp_action(action, indentation, name):
    if not action: return "", indentation, name
    elif action[0] == "=":
        return f"def {action[1:]}():", indentation+1, action[1:]
    elif action[0] == "&":
        return f"if not {comp_term(action[1:])}:", indentation+1, name
    elif action[0] == "*":
        return f"for i in range({comp_term(action[1:])}):", indentation+1, name
    elif action [0] == "{":
        return "", indentation+1, name
    elif action[0] == "}":
        return "", indentation-1, name
    elif action[0] == "+":
        reg = action[1:].split(".")[0]
        inc = action[1:].split(".")[1]
        return f"bag[funs.index(\"{reg}\")] += {comp_term(inc)}", indentation, name
    elif action[0] == "-":
        reg = action[1:].split(".")[0]
        inc = action[1:].split(".")[1]
        return f"bag[funs.index(\"{reg}\")] -= {comp_term(inc)}", indentation, name
    elif action[0] == ">":
        return f"print({comp_term(action[1:])})", indentation, name
    elif action[0] == "<":
        return "input()", indentation, name
    elif action[0] == ".":
        return f"dump()", 0, name
    elif action[0] == ";":
        return f"bag[funs.index(\"{name}\")] -= 1", 0, name
    elif action[0] == "@":
        return \
        f"funs += [\"{name}\"]\n"\
        f"unquote[\"{name}\"] = {name}\n"\
        f"bag += [{action[1:-1]}]\n",\
        indentation,\
        name
    else:
        return "", indentation, name

def comp_fun_body(body):
    actions = body.split(",")
    return "\n".join(map(comp_action, actions))

def compile_line(line):
    #V0.1: Only primitives <-
    #V0.2: control flow (insofar as), negative addition
    #V0.3: multiarg functions, naming lines
    (action_, indentation, name) = ("", 0, "")
    for action in line.split(" "):
        old_indentation = indentation
        action_, indentation, name = comp_action(action, indentation, name)
        compiled.write(2*old_indentation*" " + action_ + "\n")
    
    # name = line.split(" ")[0].split(":")
    # body = line.split(" ")[1]
    # name_comp = f"" \
    # f"bag += [1]\n" \
    # f"funs += [\"{name[0]}\"]\n" \
    # f"def {name[0]}():\n"
    # body_comp = f"" \
    # + comp_fun_body(body) + "\n" \
    # + f"  bag[funs.index(\"{name[0]}\")] -= 1 \n" \
    # + f"unquote[\"{name[0]}\"] = {name[0]}\n"
    # return name_comp + body_comp

compiled.write(
"from numpy.random import choice\n\
\n\
def Rectify(x):\n\
  if x <= 0: return 0\n\
  else: return x\n\
\n\
def Normalize(l):\n\
  return list(map(lambda x: x / sum(l), l))\n\
\n\
def dump():\n\
  global bag\n\
  bag = list(map(lambda x: 0, bag))\n\
\n\
funs = []\n\
bag = []\n\
unquote = {}\n\
\n")

# compiled.write("\n".join(map(compile_line, uncompiled_lines)))
for line in uncompiled_lines: compile_line(line)

compiled.write("\n")
compiled.write("while sum(map(abs, bag)) > 0:\n")
compiled.write("  unquote[choice(funs, p=Normalize(list(map(Rectify, bag))))]()")

compiled.close()