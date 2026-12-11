// L09 Q7: the legacy method of the statement, verbatim. Do not "fix" it: the tests pin what it does.
public static class LegacyPricing
{
    public static decimal Total(string tier, int qty, decimal unit, string? coupon)
    {
        decimal t = qty * unit;
        if (tier == "B") t = t * 0.95m;
        else if (tier == "C") { if (qty > 10) t = t * 0.9m; else t = t - 2; }
        if (coupon != null && coupon.StartsWith("X")) t -= 5;
        if (coupon == "XMAS" && qty >= 3) t *= 0.97m;
        if (t < 0) t = 0;
        return Math.Round(t, 2);
    }
}
