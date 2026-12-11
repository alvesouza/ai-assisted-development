// L09 Q8: tests made possible by the seams; no database, no real clock.
sealed class FixedClock(DateTimeOffset now) : TimeProvider
{
    public override DateTimeOffset GetUtcNow() => now;
    public override TimeZoneInfo LocalTimeZone => TimeZoneInfo.Utc;
}

sealed class OneInvoice(Invoice inv) : IInvoiceSource
{
    public Invoice Load(int id) => inv;
}

public class LateFeeTests
{
    static LateFeeService At(string today, Invoice inv) =>
        new(new OneInvoice(inv), new FixedClock(DateTimeOffset.Parse(today + "T12:00:00Z")));

    [Fact] public void Not_late_on_due_date() =>
        Assert.Equal(0m, At("2026-03-10", new(1, new DateTime(2026, 3, 10), 100m)).FeeFor(1));

    [Fact] public void Half_per_day_late() =>
        Assert.Equal(2.0m, At("2026-03-14", new(1, new DateTime(2026, 3, 10), 100m)).FeeFor(1));

    [Fact] public void Capped_at_ten_percent() =>
        Assert.Equal(10m, At("2026-05-01", new(1, new DateTime(2026, 3, 10), 100m)).FeeFor(1));

    [Fact] public void Legacy_class_cannot_run_in_a_harness() =>
        Assert.Throws<InvalidOperationException>(() => new LateFeeServiceLegacy().FeeFor(1));
}
