// Scan canonical ASCII KMX exported by kickmix. Arguments: path, reserved prefix, width.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;

int main(int argc, char** argv) {
    if (argc != 4) return 2;
    ifstream file(argv[1], ios::binary);
    int prefix = stoi(argv[2]), width = stoi(argv[3]);
    if (!file || prefix < 0 || width < prefix) return 2;
    vector<bool> active(width);
    vector<long long> histogram(width - prefix + 1);
    int live = 0, peak = 0, depth = 0;
    long long lines = 0, first = 0, resets = 0, conditional = 0, nonlinear = 0;
    string line;
    while (getline(file, line)) {
        ++lines;
        if (line.starts_with("PUSH_CONDITION ")) ++depth;
        if (line.starts_with("POP_CONDITION") && --depth < 0) return 3;
        if (line.starts_with("CCX ") || line.starts_with("CCZ ")) ++nonlinear;
        int target = -1;
        if (!line.starts_with("APPEND_TO_REGISTER ")) {
            for (size_t pos = 0; (pos = line.find(" q", pos)) != string::npos;) {
                pos += 2;
                if (pos == line.size() || !isdigit(line[pos])) return 4;
                int q = 0;
                while (pos < line.size() && isdigit(line[pos])) q = 10*q + line[pos++] - '0';
                if (q >= width) return 4;
                if (q < prefix) continue;
                target = q;
                if (!active[q]) {
                    active[q] = true;
                    ++live;
                }
            }
        }
        ++histogram[live];
        if (live > peak) {
            peak = live;
            first = lines;
        }
        if (target >= 0 && (line.starts_with("HMR ") || line.starts_with("R "))) {
            if (depth || line.find(" if ") != string::npos) ++conditional;
            else {
                active[target] = false;
                --live;
                ++resets;
            }
        }
    }
    if (depth || !file.eof()) return 5;
    cout << "{\"lines\":" << lines << ",\"nonlinear\":" << nonlinear
         << ",\"peak_scratch\":" << peak << ",\"first_peak_line\":" << first
         << ",\"peak_lines\":" << histogram[peak] << ",\"scratch_resets\":" << resets
         << ",\"conditional_scratch_resets\":" << conditional << ",\"histogram\":[";
    for (size_t i = 0; i < histogram.size(); ++i) cout << (i ? "," : "") << histogram[i];
    cout << "]}\n";
}
