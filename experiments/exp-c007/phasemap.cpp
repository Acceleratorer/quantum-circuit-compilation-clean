// The inverse circuit's phase for every x, split into the part the rotations' angles control and the rest.
//
// Runs the all-zero-outcome trace bit-sliced over x = 1..max_x. Clifford and T phases are counted mod 8 in
// eighths of a turn; each rotation of another angle is recorded as the bit set of its wire at that moment, in
// circuit order, so that the phase of any choice of those angles is c(x)/8 + sum_j angle_j * y_j(x) / 2 turns.
//
//   g++ -O3 -march=native -static -std=c++20 phasemap.cpp -o phasemap && ./phasemap circuit.kmx 3133452 out_dir
// writes out_dir/clifford.u8 (c per x), out_dir/rotations.u64 (one bit set per rotation) and out_dir/rotations.txt.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
typedef uint64_t u64;

int main(int argc, char** argv) {
    long max_x = atol(argv[2]); string out = argv[3];
    int W = (max_x + 63) / 64, wires = 64;
    vector<vector<u64>> q(wires, vector<u64>(W)), c(3, vector<u64>(W));
    vector<u64> all(W, ~0ull);
    if (max_x % 64) all[W - 1] = (1ull << (max_x % 64)) - 1;
    for (long i = 0; i < max_x; i++) for (int k = 0; k < 22; k++) q[k][i / 64] |= ((u64)(i + 1) >> k & 1) << (i % 64);
    auto init = q;
    auto add = [&](int k, const vector<u64>& m) {  // c += k (mod 8) where m
        for (int w = 0; w < W; w++) {
            u64 a0 = c[0][w], a1 = c[1][w], b0 = k & 1 ? m[w] : 0, b1 = k & 2 ? m[w] : 0, b2 = k & 4 ? m[w] : 0;
            u64 s0 = a0 ^ b0, k0 = a0 & b0, s1 = a1 ^ b1 ^ k0, k1 = (a1 & b1) | (k0 & (a1 ^ b1));
            c[0][w] = s0; c[1][w] = s1; c[2][w] ^= b2 ^ k1;
        }
    };
    ifstream in(argv[1]); string text; int line = 0;
    vector<char> stack{1}; map<int, int> bit; vector<u64> tmp(W);
    FILE* rot = fopen((out + "/rotations.u64").c_str(), "wb"); FILE* txt = fopen((out + "/rotations.txt").c_str(), "w");
    auto num = [](const string& s) { return atoi(s.c_str() + 1); };
    int nrot = 0, nt = 0;
    while (getline(in, text)) {
        line++;
        istringstream ss(text); vector<string> t; for (string s; ss >> s;) t.push_back(s);
        if (t.empty()) continue;
        bool on = stack.back();
        if (t.size() > 2 && t[t.size() - 2] == "if") { on = on && bit[num(t.back())]; t.resize(t.size() - 2); }
        const string& o = t[0];
        if (o == "PUSH_CONDITION") { stack.push_back(on); continue; }
        if (o == "POP_CONDITION") { stack.pop_back(); continue; }
        if (!on) continue;
        auto& A = q[t.size() > 1 && t[1][0] == 'q' ? num(t[1]) : 0];
        if (o == "BIT_INVERT") bit[num(t[1])] ^= 1;
        else if (o == "X") for (int w = 0; w < W; w++) A[w] ^= all[w];
        else if (o == "CX") { auto& B = q[num(t[2])]; for (int w = 0; w < W; w++) B[w] ^= A[w]; }
        else if (o == "SWAP") swap(A, q[num(t[2])]);
        else if (o == "CCX") { auto &B = q[num(t[2])], &C = q[num(t[3])]; for (int w = 0; w < W; w++) C[w] ^= A[w] & B[w]; }
        else if (o == "CSWAP") { auto &B = q[num(t[2])], &C = q[num(t[3])]; for (int w = 0; w < W; w++) { u64 d = A[w] & (B[w] ^ C[w]); B[w] ^= d; C[w] ^= d; } }
        else if (o == "HMR" || o == "R") { if (o == "HMR") bit[num(t[2])] = 0; fill(A.begin(), A.end(), 0); }
        else if (o == "Z") add(4, A);
        else if (o == "NEG") add(4, all);
        else if (o == "CZ") { auto& B = q[num(t[2])]; for (int w = 0; w < W; w++) tmp[w] = A[w] & B[w]; add(4, tmp); }
        else if (o == "CCZ") { auto &B = q[num(t[2])], &C = q[num(t[3])]; for (int w = 0; w < W; w++) tmp[w] = A[w] & B[w] & C[w]; add(4, tmp); }
        else if (o == "Z_POW") {
            const string& a = t[2]; int k = -1;
            for (int e = 0; e < 8; e++) { char s[16]; snprintf(s, sizeof s, "%g", e * 0.25); if (a == s) k = e; }
            if (k >= 0) { add(k, A); nt += k % 2; }
            else { fwrite(A.data(), 8, W, rot); fprintf(txt, "%d q%d %s\n", line, num(t[1]), a.c_str()); nrot++; }
        }
        else if (o != "APPEND_TO_REGISTER" && o != "REGISTER") { fprintf(stderr, "unknown op %s at line %d\n", o.c_str(), line); return 1; }
    }
    if (q != init) { puts("final state differs from the initial state"); return 1; }
    vector<uint8_t> cv(max_x);
    for (long i = 0; i < max_x; i++) cv[i] = (c[0][i / 64] >> (i % 64) & 1) | (c[1][i / 64] >> (i % 64) & 1) << 1 | (c[2][i / 64] >> (i % 64) & 1) << 2;
    FILE* f = fopen((out + "/clifford.u8").c_str(), "wb"); fwrite(cv.data(), 1, max_x, f); fclose(f); fclose(rot); fclose(txt);
    printf("%d rotations, %d T-like gates in this trace, %ld inputs\n", nrot, nt, max_x);
}
