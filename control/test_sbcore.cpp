// SPDX-License-Identifier: AGPL-3.0-or-later
// g++ -std=c++17 -Wall -Wextra -Werror -O2 control/test_sbcore.cpp -o /tmp/t && /tmp/t
#include "sbcore.hpp"
#include <cstdio>
using namespace sb;
static int bad = 0;
#define CHECK(c) do { if (!(c)) { std::printf("FAIL line %d: %s\n", __LINE__, #c); ++bad; } } while (0)

struct Bath { float t = 20; void step(float w, float dt) { t += dt * (w - 3.0f * (t - 20)) / (11.4f * 4186); } };   // SB-CIR, 12 qt
static const Limits BATH{95, 4, 0.5f, 120, 48 * 3600, 0.4f, 0.0004f};

int main() {
    {   // reaches 60 C, holds within 0.2 C, overshoots under 0.5 C
        Heater h(BATH, 1100); Bath b; h.start(60); float peak = 0, lo = 99; int t60 = 0;
        for (int s = 0; s < 3 * 3600; ++s) { auto o = h.step({b.t, b.t, true, false, 1100}, 1); b.step(o.relay ? o.duty * 1100 : 0, 1);
            CHECK(o.fault == Fault::None); if (!t60 && b.t > 59.5f) t60 = s; peak = std::max(peak, b.t); if (s > 7200) lo = std::min(lo, b.t); }
        std::printf("bath: 59.5 C at %.1f min, peak %.2f C, lowest after 2 h %.2f C\n", t60 / 60.0, peak, lo);
        CHECK(t60 && t60 < 35 * 60); CHECK(peak < 60.5f); CHECK(lo > 59.8f);
    }
    auto one = [](Inputs in, Fault want) { Heater h(BATH, 1100); h.start(60); auto o = h.step(in, 1); CHECK(o.fault == want && !o.relay && o.duty == 0);
        h.start(60); o = h.step({30, 30, true, false, 1100}, 1); CHECK(!o.relay && o.fault == want);        // latched
        h.reset(); h.start(60); o = h.step({30, 30, true, false, 1100}, 1); CHECK(o.relay); };
    one({30, 30, true, true, 1100}, Fault::Stop);
    one({NAN, 30, true, false, 1100}, Fault::SensorOpen);
    one({30, NAN, true, false, 1100}, Fault::SensorOpen);
    one({30, 40, true, false, 1100}, Fault::SensorsDisagree);
    one({96, 96, true, false, 1100}, Fault::OverTemp);
    one({30, 30, false, false, 1100}, Fault::Interlock);
    {   // both sensors fallen out of the bath: temperature never rises
        Heater h(BATH, 1100); h.start(60); Output o{}; int s = 0; for (; s < 600 && o.fault == Fault::None; ++s) o = h.step({22, 22, true, false, 1100}, 1);
        CHECK(o.fault == Fault::NoRise && !o.relay && s <= 121);
    }
    {   // half power must not look like a dead element; no grant means no heat and no false trip
        Heater h(BATH, 1100); Bath b; h.start(60); Output o{}; for (int s = 0; s < 3600; ++s) { o = h.step({b.t, b.t, true, false, 600}, 1); b.step(o.duty * 1100, 1); CHECK(o.duty * 1100 <= 600.1f); }
        CHECK(o.fault == Fault::None);
        Heater z(BATH, 1100); z.start(60); for (int s = 0; s < 3600; ++s) o = z.step({20, 20, true, false, 0}, 1); CHECK(o.fault == Fault::None && o.duty == 0);
    }
    {   // walk-away limit
        Limits l = BATH; l.max_run_s = 10; Heater h(l, 1100); h.start(60); Output o{}; for (int s = 0; s < 12; ++s) o = h.step({60, 60, true, false, 1100}, 1); CHECK(o.fault == Fault::TooLong);
    }
    {   // oven, pizza oven and two burners all ask for everything, in random order, with dropouts
        LoadBudget<4> bus(1750); uint32_t r = 1; const float want[4] = {1750, 1600, 1800, 1400};
        float held[4] = {}, age[4] = {};                          // what each appliance believes it may draw
        for (int s = 0; s < 200000; ++s) { r = r * 1664525u + 1013904223u; int id = (r >> 16) & 3; bool heard = (r >> 20) & 7;
            if (heard) { held[id] = bus.request(id, (r >> 24) & 1 ? want[id] : 0, 200); age[id] = 0; }
            bus.tick(0.5f); float real = 0;
            for (int i = 0; i < 4; ++i) { if ((age[i] += 0.5f) > bus.timeout_s()) held[i] = 0; real += held[i]; }
            CHECK(bus.total() <= 1750.01f); CHECK(real <= 1750.01f); if (bad) break; }
        LoadBudget<2> b2(1750); CHECK(b2.request(0, 1200) == 1200); CHECK(b2.request(1, 1400) == 550); b2.tick(4); CHECK(b2.request(1, 1400) == 550); b2.tick(4); CHECK(b2.request(1, 1400) == 1400);
        CHECK(b2.request(7, 100) == 0);
    }
    std::puts(bad ? "FAILED" : "all control tests passed"); return bad != 0;
}
