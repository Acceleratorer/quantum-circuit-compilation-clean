// Which measured bits really need a paid sign repair?
//
// HMR w b leaves the sign (-1)^(b*g), where g was the value of wire w. The repair is free if g is a sum of products
// of two wires that are live together at some later time (CZ and Z are free and may wait). Walking backward from the
// end, `basis` holds every such product: a gate that adds p to some wires adds the products p*y for the other wires y, and
// before an HMR the wire still held g, which adds the products g*y. So a repair that a later bit already pays for is
// free for an earlier one (a Z on the later wire before it is measured), and `needed` counts independent repairs.
//
// All outcomes are 0 in this trace, so no repair block runs and the values are those that every run shares.
//
//   g++ -O3 -march=native -static -fopenmp -std=c++20 ledger.cpp -o ledger && ./ledger circuit.kmx inputs.u64 [first_line]
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
#include <omp.h>
using namespace std;
typedef uint64_t u64;
static int W;                       // words per vector
typedef vector<u64> Vec;            // W words of samples

struct Op { int line; char kind; int a, b, c; int bit; };  // kinds: X, C(X), T(offoli), S(wap), F(redkin), H(MR), R

struct Basis {
    vector<Vec> rows; vector<int> at;  // at[column] = row or -1
    explicit Basis(int n) : at(n, -1) {}
    // Reduce v by the first `upto` rows; returns its lowest remaining column or -1.
    int reduce(u64* v, size_t upto) const {
        for (int w = 0; w < W; w++) {
            u64 skip = 0;
            while (u64 x = v[w] & ~skip) {
                int c = w * 64 + countr_zero(x);
                int r = at[c];
                if (r < 0 || size_t(r) >= upto) { skip |= x & -x; continue; }
                const u64* p = rows[r].data();
                for (int k = w; k < W; k++) v[k] ^= p[k];
            }
        }
        for (int w = 0; w < W; w++) if (v[w]) return w * 64 + countr_zero(v[w]);
        return -1;
    }
    // Rows are kept so that each pivot is its row's lowest column at insertion.
    bool insert(Vec& v) {
        int c = reduce(v.data(), rows.size());
        if (c < 0) return false;
        at[c] = rows.size(); rows.push_back(v); return true;
    }
};

int main(int argc, char** argv) {
    ifstream in(argv[1]); string text; int line = 0, wires = 0, first = argc > 3 ? atoi(argv[3]) : 0;
    vector<Op> ops; vector<char> stack{1}; map<int, int> bit;
    auto num = [](const string& s) { return atoi(s.c_str() + 1); };
    while (getline(in, text)) {
        line++;
        istringstream ss(text); vector<string> t; for (string s; ss >> s;) t.push_back(s);
        if (t.empty()) continue;
        bool on = stack.back();
        if (t.size() > 2 && t[t.size() - 2] == "if") { on = on && bit[num(t.back())]; t.resize(t.size() - 2); }
        const string& o = t[0];
        for (size_t i = 1; i < t.size(); i++) if (t[i][0] == 'q') wires = max(wires, num(t[i]) + 1);
        if (o == "PUSH_CONDITION") { stack.push_back(on); continue; }
        if (o == "POP_CONDITION") { stack.pop_back(); continue; }
        if (!on) continue;
        if (o == "BIT_INVERT") bit[num(t[1])] ^= 1;
        else if (o == "X") ops.push_back({line, 'X', num(t[1])});
        else if (o == "CX") ops.push_back({line, 'C', num(t[1]), num(t[2])});
        else if (o == "CCX") ops.push_back({line, 'T', num(t[1]), num(t[2]), num(t[3])});
        else if (o == "SWAP") ops.push_back({line, 'S', num(t[1]), num(t[2])});
        else if (o == "CSWAP") ops.push_back({line, 'F', num(t[1]), num(t[2]), num(t[3])});
        else if (o == "HMR") { bit[num(t[2])] = 0; ops.push_back({line, 'H', num(t[1]), 0, 0, num(t[2])}); }
        else if (o == "R") ops.push_back({line, 'R', num(t[1])});
    }
    ifstream f(argv[2], ios::binary); vector<u64> xs; for (u64 x; f.read((char*)&x, 8);) xs.push_back(x);
    int n = xs.size() / 64 * 64; W = n / 64;
    vector<Vec> q(wires, Vec(W)); Vec ones(W);
    for (int i = 0; i < n; i++) for (int k = 0; k < 22 && k < wires; k++) q[k][i / 64] |= (xs[i] >> k & 1) << (i % 64);
    for (int w = 0; w < W; w++) ones[w] = ~0ull;
    vector<Vec> init = q, prod(ops.size());
    // Forward: record each value gate's product and each measured garbage.
    auto xorv = [](Vec& a, const Vec& b) { for (int w = 0; w < W; w++) a[w] ^= b[w]; };
    for (size_t j = 0; j < ops.size(); j++) {
        Op& o = ops[j];
        if (o.kind == 'X') xorv(q[o.a], ones);
        else if (o.kind == 'C') xorv(q[o.b], q[o.a]);
        else if (o.kind == 'S') swap(q[o.a], q[o.b]);
        else if (o.kind == 'T') { Vec p(W); for (int w = 0; w < W; w++) p[w] = q[o.a][w] & q[o.b][w]; xorv(q[o.c], p); prod[j] = p; }
        else if (o.kind == 'F') { Vec p(W); for (int w = 0; w < W; w++) p[w] = q[o.a][w] & (q[o.b][w] ^ q[o.c][w]); xorv(q[o.b], p); xorv(q[o.c], p); prod[j] = p; }
        else { prod[j] = q[o.a]; fill(q[o.a].begin(), q[o.a].end(), 0); }
    }
    if (q != init) { puts("final state differs from the initial state"); return 1; }
    printf("%d wires, %zu executed value ops, %d samples\n", wires, ops.size(), n); fflush(stdout);
    // Backward: grow the span of free signs, test each measured garbage.
    Basis B(n); auto t0 = chrono::steady_clock::now();
    auto add_all = [&](vector<Vec>& vs) {
        size_t have = B.rows.size();
        #pragma omp parallel for schedule(dynamic, 1)
        for (size_t i = 0; i < vs.size(); i++) B.reduce(vs[i].data(), have);
        for (Vec& v : vs) B.insert(v);
    };
    {
        vector<Vec> vs{ones};
        for (int i = 0; i < wires; i++) { vs.push_back(q[i]); for (int k = 0; k < i; k++) { Vec v(W); for (int w = 0; w < W; w++) v[w] = q[i][w] & q[k][w]; vs.push_back(v); } }
        add_all(vs);
    }
    int needed = 0, freebits = 0;
    for (size_t j = ops.size(); j-- > 0;) {
        Op& o = ops[j];
        if (o.line < first) break;
        if (o.kind == 'H' || o.kind == 'R') {
            const Vec& g = prod[j]; Vec v = g;
            if (B.reduce(v.data(), B.rows.size()) >= 0) { needed++; printf("needed line %d b%d dims %zu\n", o.line, o.bit, B.rows.size()); }
            else freebits++;
            vector<Vec> vs{g};
            for (int i = 0; i < wires; i++) if (i != o.a) { Vec u(W); for (int w = 0; w < W; w++) u[w] = g[w] & q[i][w]; vs.push_back(u); }
            add_all(vs);
            q[o.a] = prod[j];
        } else if (o.kind == 'X') xorv(q[o.a], ones);
        else if (o.kind == 'C') xorv(q[o.b], q[o.a]);
        else if (o.kind == 'S') swap(q[o.a], q[o.b]);
        else {
            const Vec& p = prod[j]; vector<Vec> vs{p};
            // The written wires change, so p times their value is cubic (the CCZ that a CCX hides), not free.
            for (int i = 0; i < wires; i++) {
                if (i == o.c || (o.kind == 'F' && i == o.b)) continue;
                Vec v(W); for (int w = 0; w < W; w++) v[w] = p[w] & q[i][w]; vs.push_back(v);
            }
            add_all(vs);
            if (o.kind == 'T') xorv(q[o.c], p); else { xorv(q[o.b], p); xorv(q[o.c], p); }
        }
        if (j % 2000 == 0) { fprintf(stderr, "line %d dims %zu needed %d free %d, %.0f s\n", o.line, B.rows.size(), needed, freebits, chrono::duration<double>(chrono::steady_clock::now() - t0).count()); fflush(stdout); }
    }
    printf("total: %d needed, %d free, dims %zu of %d samples\n", needed, freebits, B.rows.size(), n);
}
