#include <array>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <optional>
#include <type_traits>

#define CHECK(expr) do { if (!(expr)) { std::fprintf(stderr, \
    "CHECK failed at line %d: %s\n", __LINE__, #expr); std::abort(); }} while (0)

// Fixed-capacity staging batch: rejects overflow, never overwrites.
// Restrict this introductory example to trivially copyable/default-constructible values.
template<typename T, std::size_t Capacity>
class Batch {
    static_assert(Capacity > 0, "Capacity must be positive");
    static_assert(std::is_trivially_copyable_v<T> &&
                  std::is_trivially_default_constructible_v<T> &&
                  std::is_trivially_copy_assignable_v<T>,
                  "Use simple value types");
    std::array<T, Capacity> items_{};
    std::size_t count_{0};
public:
    [[nodiscard]] bool append(T value) noexcept {
        if (count_ == Capacity) return false;
        items_[count_++] = value;
        return true;
    }
    [[nodiscard]] std::optional<T> get(std::size_t i) const noexcept {
        if (i >= count_) return std::nullopt;
        return items_[i];
    }
    [[nodiscard]] std::size_t size() const noexcept { return count_; }
    [[nodiscard]] constexpr std::size_t capacity() const noexcept { return Capacity; }
    void clear() noexcept { count_ = 0; } // Not secure erasure.
};

// A mock exclusive resource: no real bus/hardware access.
struct MockSession {
    bool active{false};
    unsigned releases{0};
    bool acquire() noexcept {
        if (active) return false;
        active = true;
        return true;
    }
    void release() noexcept { active = false; ++releases; }
};

class SessionGuard {
    MockSession& session_;
    bool owns_;
public:
    explicit SessionGuard(MockSession& session) noexcept
        : session_(session), owns_(session_.acquire()) {}
    ~SessionGuard() { if (owns_) session_.release(); }
    SessionGuard(const SessionGuard&) = delete;
    SessionGuard& operator=(const SessionGuard&) = delete;
    SessionGuard(SessionGuard&&) = delete;
    SessionGuard& operator=(SessionGuard&&) = delete;
    [[nodiscard]] bool valid() const noexcept { return owns_; }
};

bool mock_read(MockSession& session, bool simulate_error) {
    SessionGuard guard{session};
    if (!guard.valid()) return false;
    if (simulate_error) return false;
    return true;
}

int main() {
    Batch<std::uint16_t, 3> batch;
    CHECK(batch.capacity() == 3);
    CHECK(!batch.get(0).has_value());
    CHECK(batch.append(0));
    CHECK(batch.append(10));
    CHECK(batch.append(42));
    CHECK(!batch.append(99));
    CHECK(batch.size() == 3);
    CHECK(batch.get(0).value_or(100) == 0);
    CHECK(batch.get(2).value_or(100) == 42);
    CHECK(!batch.get(3).has_value());
    batch.clear();
    CHECK(!batch.get(0).has_value());
    CHECK(batch.append(7));
    CHECK(batch.get(0).value_or(100) == 7);
    MockSession session;
    CHECK(mock_read(session, false));
    CHECK(!session.active && session.releases == 1);
    CHECK(!mock_read(session, true));
    CHECK(!session.active && session.releases == 2);
    CHECK(session.acquire());
    CHECK(!mock_read(session, false));
    CHECK(session.active && session.releases == 2);
    session.release();
    CHECK(!session.active && session.releases == 3);
    std::puts("PASS: bounded batch and mock session ownership");
}
