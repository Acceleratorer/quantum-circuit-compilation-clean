#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <map>
#include <string>
using namespace std;

// Canonical KMX only. Track the last incompatible use for each operand.
int main(int argc, char** argv) {
    if (argc != 2) return 2;
    ifstream file(argv[1], ios::binary);
    if (!file) return 2;
    array<int, 1024> reads{}, writes{};
    // Key = pattern, shared operands. Map each free operand to its latest line.
    map<array<int, 3>, map<int, int>> pending;
    int last_end = 0;
    int line = 0, depth = 0, total = 0, eligible = 0, pairs = 0;
    auto match = [&](int kind, int a, int b, int c) {
        auto& bucket = pending[{kind, a, b}];
        for (auto it = bucket.begin(); it != bucket.end();) {
            auto [d, prev] = *it;
            // kind 0: controls a,b. kind 1: control a and target b. kind 2: phases.
            int barrier = max({last_end, writes[a], kind == 1 ? reads[b] : writes[b],
                               kind == 0 ? reads[d] : writes[d]});
            if (prev <= barrier) {
                it = bucket.erase(it);
                continue;
            }
            ++it;
            if (d == c) continue;
            if (pairs++) cout << ',';
            cout << '[' << prev << ',' << line << ',' << kind << ',' << a << ',' << b
                 << ',' << d << ',' << c << ']';
            last_end = line;
            return true;
        }
        bucket[c] = line;
        return false;
    };
    string s;
    cout << "{\"pairs\":[";
    while (getline(file, s)) {
        ++line;
        if (s.starts_with("PUSH_CONDITION ")) ++depth;
        if (s.starts_with("POP_CONDITION") && --depth < 0) return 3;
        int q[3], n = 0;
        for (size_t p = 0; (p = s.find(" q", p)) != string::npos;) {
            p += 2;
            if (n == 3 || p == s.size() || !isdigit(s[p])) return 4;
            int v = 0;
            while (p < s.size() && isdigit(s[p])) v = v*10 + s[p++] - '0';
            if (v >= 1024) return 4;
            q[n++] = v;
        }
        if (!n) continue;
        bool x = s.starts_with("CCX "), z = s.starts_with("CCZ ");
        if (x || z) {
            if (n != 3) return 5;
            ++total;
            if (!depth && s.find(" if ") == string::npos) {
                ++eligible;
                if (q[0] > q[1]) swap(q[0], q[1]);
                if (z) sort(q, q + 3);
                if (x) {
                    if (match(0, q[0], q[1], q[2]) || match(1, q[0], q[2], q[1]) ||
                        match(1, q[1], q[2], q[0])) continue;
                } else {
                    if (match(2, q[0], q[1], q[2]) || match(2, q[0], q[2], q[1]) ||
                        match(2, q[1], q[2], q[0])) continue;
                }
            }
        }
        if (x || s.starts_with("CX ") || s.starts_with("X ")) {
            writes[q[--n]] = line;
        } else if (!(z || s.starts_with("CZ ") || s.starts_with("Z "))) {
            for (int i = 0; i < n; ++i) writes[q[i]] = line;
        }
        for (int i = 0; i < n; ++i) reads[q[i]] = line;
    }
    if (depth || !file.eof()) return 6;
    cout << "],\"lines\":" << line << ",\"nonlinear\":" << total
         << ",\"eligible\":" << eligible << ",\"pair_count\":" << pairs << "}\n";
}
