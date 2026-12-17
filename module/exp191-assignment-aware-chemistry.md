# exp-191 component note

Kozykappa's checkpoint changes the chemistry weight matrix `W` and `H2_I`
while keeping `U`, angle words, tree, and all 15 loaders unchanged from the
V25 portfolio. `build.py` parses literal notebook assignments with Python's
AST, verifies the checkpoint digest, and refuses a base archive whose fixed
chemistry arrays differ. No notebook code is executed. The official chemistry
verifier reports `244110440.1842824`; the table is only about `6e-12` inside
each error gate, so the hosted result is decisive.
