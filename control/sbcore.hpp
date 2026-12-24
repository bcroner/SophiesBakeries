// SPDX-License-Identifier: AGPL-3.0-or-later
// SB-CORE: shared control logic for every SophiesBakeries heater. No hardware access, no heap, C++17.
//
// This is the SECOND line of defence. Every heater also needs a hard-wired thermal cutoff that opens
// the mains with no software involved, because a shorted solid-state relay ignores this code.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>

namespace sb {

enum class Fault : uint8_t { None, SensorOpen, SensorsDisagree, OverTemp, NoRise, Interlock, Stop, TooLong };

struct Limits {
    float max_c;            // over-temperature trip
    float disagree_c;       // largest allowed gap between the two sensors
    float rise_c;           // must gain at least this much ...
    float rise_window_s;    // ... in this long at high duty, or the sensor has fallen off / the element is dead
    float max_run_s;        // walk-away limit
    float kp, ki;           // duty per C, duty per C per second
};

struct Inputs {
    float t1_c, t2_c;       // NaN = open circuit
    bool  interlock_ok;     // water level, door, pan present, bowl in place
    bool  stop;             // red button (also hard-wired to the relay)
    float granted_w;        // from LoadBudget
};

struct Output { bool relay; float duty; Fault fault; };   // relay = mains contactor, duty = 0..1

// A fault latches: heat stays off until reset() is called by a person.
class Heater {
public:
    Heater(const Limits& l, float rated_w) : l_(l), rated_(rated_w) {}
    void start(float set_c) { if (fault_ == Fault::None) { set_ = std::min(set_c, l_.max_c - 5); on_ = true; run_ = win_ = integ_ = 0; ref_ = NAN; duty_ = 0; } }
    void off()   { on_ = false; duty_ = 0; }
    void reset() { fault_ = Fault::None; off(); }
    float wants_w() const { return on_ ? rated_ : 0; }

    Output step(const Inputs& in, float dt) {
        const float t = std::max(in.t1_c, in.t2_c);
        if (in.stop) trip(Fault::Stop);
        else if (std::isnan(in.t1_c) || std::isnan(in.t2_c)) trip(Fault::SensorOpen);
        else if (t > l_.max_c) trip(Fault::OverTemp);
        else if (std::fabs(in.t1_c - in.t2_c) > l_.disagree_c) trip(Fault::SensorsDisagree);
        else if (on_ && !in.interlock_ok) trip(Fault::Interlock);
        else if (on_ && (run_ += dt) > l_.max_run_s) trip(Fault::TooLong);
        if (!on_ || fault_ != Fault::None) return {false, 0, fault_};

        const float cap = std::clamp(in.granted_w / rated_, 0.0f, 1.0f);
        const float e = set_ - t, raw = l_.kp * e + integ_;
        duty_ = std::clamp(raw, 0.0f, cap);
        if (raw == duty_ || (raw > duty_) != (e > 0)) integ_ = std::clamp(integ_ + l_.ki * e * dt, 0.0f, 1.0f);   // anti-windup

        // Sensor-off / dead-element test, only while heating hard and well below the set point.
        if (duty_ > 0.5f && e > 2 * l_.rise_c) {
            if (std::isnan(ref_)) { ref_ = t; win_ = 0; }
            if ((win_ += dt) >= l_.rise_window_s) { if (t - ref_ < l_.rise_c) trip(Fault::NoRise); ref_ = t; win_ = 0; }
        } else ref_ = NAN;
        return fault_ == Fault::None ? Output{true, duty_, fault_} : Output{false, 0, fault_};
    }
private:
    void trip(Fault f) { if (fault_ == Fault::None) fault_ = f; on_ = false; duty_ = 0; }
    Limits l_; float rated_, set_ = 0, run_ = 0, win_ = 0, integ_ = 0, ref_ = NAN, duty_ = 0; bool on_ = false; Fault fault_ = Fault::None;
};

// SB-LINK: appliances on one circuit share a watt limit. An appliance may draw only what it was granted,
// and a silent appliance loses its grant. An appliance that hears nothing must assume zero.
// A lapsed grant is held in reserve for a further timeout, so the total stays safe while a cut-off
// appliance notices and shuts down.
template <int N> class LoadBudget {
public:
    explicit LoadBudget(float limit_w, float timeout_s = 3) : limit_(limit_w), timeout_(timeout_s) {}
    // First come, first served: power already granted is never taken away to serve another.
    float request(int id, float want_w, float min_w = 0) {
        if (id < 0 || id >= N) return 0;
        a_[id].age = 0;
        float others = 0; for (int i = 0; i < N; ++i) if (i != id) others += a_[i].grant;
        float g = std::min(std::max(0.0f, want_w), std::max(0.0f, limit_ - others));
        return a_[id].grant = (g < min_w ? 0 : g);
    }
    void tick(float dt) { for (auto& x : a_) if ((x.age += dt) > 2 * timeout_) x.grant = 0; }
    float timeout_s() const { return timeout_; }
    float total() const { float s = 0; for (auto& x : a_) s += x.grant; return s; }
private:
    struct A { float grant = 0, age = 0; };
    std::array<A, N> a_{}; float limit_, timeout_;
};

} // namespace sb
