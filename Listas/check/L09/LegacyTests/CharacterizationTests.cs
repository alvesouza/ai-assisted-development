// L09 Q7: characterization tests for LegacyPricing.Total. Step 1 of the procedure used
// expected = -1 everywhere; the failure messages gave the actual values written below.
public class LegacyPricingCharacterization
{
    [Theory]
    [InlineData("A", 1, "10.00", null, "10.00")]    // plain tier
    [InlineData("B", 4, "2.50", null, "9.50")]      // tier B: 5% off
    [InlineData("C", 11, "1.00", null, "9.90")]     // tier C, qty > 10: 10% off
    [InlineData("C", 10, "1.00", null, "8.00")]     // tier C, qty = 10: minus 2 per order
    [InlineData("C", 1, "1.50", null, "0")]         // minus 2 goes negative, clamped to 0
    [InlineData("A", 3, "10", "XMAS", "24.25")]     // X-coupon minus 5, then XMAS 3% off
    [InlineData("A", 2, "10", "XMAS", "15")]        // XMAS needs qty >= 3
    [InlineData("A", 3, "10", "xmas", "30")]        // coupon match is case-sensitive
    [InlineData("b", 4, "2.50", null, "10.00")]     // tier match is case-sensitive
    [InlineData("A", 1, "2.345", null, "2.34")]     // Math.Round is banker's rounding
    public void Total_is_pinned(string tier, int qty, string unit, string? coupon, string expected)
    {
        var actual = LegacyPricing.Total(tier, qty, decimal.Parse(unit, System.Globalization.CultureInfo.InvariantCulture), coupon);
        Assert.Equal(decimal.Parse(expected, System.Globalization.CultureInfo.InvariantCulture), actual);
    }
}
