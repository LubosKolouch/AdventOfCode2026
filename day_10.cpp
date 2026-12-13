#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <queue>
#include <unordered_map>
#include <algorithm>
#include <cstdint>
#include <chrono>

using namespace std;

struct Comp {
    int n;
    int start, target;
    vector<vector<int>> nxt; // [n][4]
    vector<vector<vector<int>>> rev; // [n][4]
    vector<int> d1;
};

const int DR[4] = {-1, 1, 0, 0};
const int DC[4] = {0, 0, -1, 1};

Comp build_comp(const vector<string>& grid, int sr, int sc) {
    int R = grid.size(), C = grid[0].size();
    vector<pair<int,int>> cells;
    vector<vector<int>> id(R, vector<int>(C, -1));
    queue<pair<int,int>> q;
    id[sr][sc] = 0;
    cells.push_back({sr, sc});
    q.push({sr, sc});
    int target = -1;
    while (!q.empty()) {
        auto [r, c] = q.front(); q.pop();
        if (grid[r][c] == 'S') target = id[r][c];
        for (int d = 0; d < 4; ++d) {
            int nr = r + DR[d], nc = c + DC[d];
            if (nr >= 0 && nr < R && nc >= 0 && nc < C && grid[nr][nc] != '#' && id[nr][nc] == -1) {
                id[nr][nc] = cells.size();
                cells.push_back({nr, nc});
                q.push({nr, nc});
            }
        }
    }
    int n = cells.size();
    Comp cp;
    cp.n = n;
    cp.start = 0;
    cp.target = target;
    cp.nxt.assign(n, vector<int>(4));
    cp.rev.assign(n, vector<vector<int>>(4));
    for (int u = 0; u < n; ++u) {
        auto [r, c] = cells[u];
        for (int d = 0; d < 4; ++d) {
            int nr = r + DR[d], nc = c + DC[d];
            int v = (nr >= 0 && nr < R && nc >= 0 && nc < C && id[nr][nc] != -1) ? id[nr][nc] : u;
            cp.nxt[u][d] = v;
            cp.rev[v][d].push_back(u);
        }
    }
    cp.d1.assign(n, 1e9);
    cp.d1[target] = 0;
    queue<int> bq;
    bq.push(target);
    while (!bq.empty()) {
        int v = bq.front(); bq.pop();
        for (int d = 0; d < 4; ++d) {
            for (int u : cp.rev[v][d]) {
                if (cp.d1[u] > cp.d1[v] + 1) {
                    cp.d1[u] = cp.d1[v] + 1;
                    bq.push(u);
                }
            }
        }
    }
    return cp;
}

int solve_region(const vector<string>& grid) {
    int R = grid.size(), C = grid[0].size();
    vector<Comp> comps;
    for (int r = 0; r < R; ++r) {
        for (int c = 0; c < C; ++c) {
            if (grid[r][c] == '@') {
                comps.push_back(build_comp(grid, r, c));
            }
        }
    }
    int K = comps.size();
    if (K == 1) return comps[0].d1[0];

    // Precompute pairwise exact distances d2[i][j][u * n_j + v]
    vector<vector<vector<int>>> d2(K, vector<vector<int>>(K));
    for (int i = 0; i < K; ++i) {
        for (int j = i + 1; j < K; ++j) {
            int ni = comps[i].n, nj = comps[j].n;
            vector<int> dist(ni * nj, 1e9);
            int goal = comps[i].target * nj + comps[j].target;
            dist[goal] = 0;
            queue<int> q;
            q.push(goal);
            while (!q.empty()) {
                int st = q.front(); q.pop();
                int ui = st / nj, vj = st % nj;
                int cd = dist[st];
                for (int d = 0; d < 4; ++d) {
                    for (int pi : comps[i].rev[ui][d]) {
                        for (int pj : comps[j].rev[vj][d]) {
                            int pst = pi * nj + pj;
                            if (dist[pst] > cd + 1) {
                                dist[pst] = cd + 1;
                                q.push(pst);
                            }
                        }
                    }
                }
            }
            d2[i][j] = move(dist);
        }
    }

    auto heuristic = [&](const vector<int>& pos) -> int {
        int h = 0;
        for (int i = 0; i < K; ++i) {
            for (int j = i + 1; j < K; ++j) {
                int val = d2[i][j][pos[i] * comps[j].n + pos[j]];
                if (val > h) h = val;
            }
        }
        return h;
    };

    // Pack state into uint64_t if possible (K <= 12, each n <= 17 -> 5 bits * 12 = 60 bits; or K <= 5, n <= 31 -> 5 bits * 5 = 25 bits; or K <= 3, n <= 127 -> 7 bits * 3 = 21 bits; or K == 2, n <= 1151 -> 11 bits * 2 = 22 bits)
    vector<int> bits(K), shift(K);
    int tot_bits = 0;
    for (int i = 0; i < K; ++i) {
        int b = 0;
        while ((1 << b) < comps[i].n) b++;
        bits[i] = b;
        shift[i] = tot_bits;
        tot_bits += b;
    }
    if (tot_bits > 64) {
        cerr << "Too many bits: " << tot_bits << endl;
        exit(1);
    }

    auto pack = [&](const vector<int>& pos) -> uint64_t {
        uint64_t key = 0;
        for (int i = 0; i < K; ++i) key |= (uint64_t(pos[i]) << shift[i]);
        return key;
    };

    vector<int> start_pos(K, 0), goal_pos(K);
    for (int i = 0; i < K; ++i) goal_pos[i] = comps[i].target;
    uint64_t start_key = pack(start_pos);
    uint64_t goal_key = pack(goal_pos);

    if (start_key == goal_key) return 0;

    // A* with buckets
    unordered_map<uint64_t, int> best_g;
    best_g.reserve(100000);
    best_g[start_key] = 0;

    int h0 = heuristic(start_pos);
    if (h0 >= 100000000) return -1;
    if (K == 2) return h0;
    vector<vector<pair<uint64_t, int>>> buckets(max(500, h0 + 100));
    buckets[h0].push_back({start_key, 0});

    vector<int> cur(K), nxt(K);
    for (int f = h0; f < (int)buckets.size(); ++f) {
        for (size_t idx = 0; idx < buckets[f].size(); ++idx) {
            auto [key, g] = buckets[f][idx];
            if (key == goal_key) return g;
            auto it = best_g.find(key);
            if (it != best_g.end() && it->second < g) continue;

            for (int i = 0; i < K; ++i) {
                cur[i] = (key >> shift[i]) & ((1 << bits[i]) - 1);
            }
            for (int d = 0; d < 4; ++d) {
                for (int i = 0; i < K; ++i) {
                    nxt[i] = comps[i].nxt[cur[i]][d];
                }
                uint64_t nkey = pack(nxt);
                int ng = g + 1;
                auto nit = best_g.find(nkey);
                if (nit == best_g.end() || ng < nit->second) {
                    best_g[nkey] = ng;
                    int nh = heuristic(nxt);
                    if (nh >= 100000000) continue;
                    int nf = ng + nh;
                    if (nf >= (int)buckets.size()) buckets.resize(nf + 100);
                    buckets[nf].push_back({nkey, ng});
                }
            }
        }
        buckets[f].clear();
        buckets[f].shrink_to_fit();
    }
    return -1;
}

int main(int argc, char** argv) {
    string fname = argc > 1 ? argv[1] : "day10/input.txt";
    ifstream fin(fname);
    vector<vector<string>> regions;
    vector<string> cur;
    string line;
    while (getline(fin, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) {
            if (!cur.empty()) { regions.push_back(cur); cur.clear(); }
        } else {
            cur.push_back(line);
        }
    }
    if (!cur.empty()) regions.push_back(cur);

    unsigned long long prod = 1;
    for (size_t i = 0; i < regions.size(); ++i) {
        auto t0 = chrono::steady_clock::now();
        int ans = solve_region(regions[i]);
        auto t1 = chrono::steady_clock::now();
        double ms = chrono::duration<double, milli>(t1 - t0).count();
        cout << "Region " << i << ": " << ans << " (" << ms << " ms)" << endl;
        prod *= (unsigned long long)ans;
    }
    cout << "Product: " << prod << endl;
    return 0;
}
