// L08 Q9: the agent's discount code (statement) against the existing helper it duplicates.
// Run: dotnet run  -- prints whether both agree on ordinary inputs and what each does on overflow.

// ---- already in the repo (statement) ----
public static class Money
{
    public static decimal ApplyPercent(decimal amount, decimal pct) =>
        Math.Round(amount * (1 - pct / 100m), 2, MidpointRounding.ToEven);
}

// ---- the agent's PR (statement) ----
public interface IDiscountCalculator { decimal Apply(decimal price, decimal pct); }
public interface IDiscountCalculatorFactory { IDiscountCalculator Create(); }

public sealed class DiscountCalculatorFactory : IDiscountCalculatorFactory
{
    // Creates a new discount calculator.
    public IDiscountCalculator Create() => new DiscountCalculator();
}

public sealed class DiscountCalculator : IDiscountCalculator
{
    // This method applies the discount to the price.
    public decimal Apply(decimal price, decimal pct)
    {
#pragma warning disable CS0472 // kept verbatim from the statement: the compiler flags it as always false
        if (pct == null) throw new ArgumentNullException(nameof(pct));
#pragma warning restore CS0472
        try
        {
            // Calculate the discounted price
            var result = price - price * pct / 100m;
            // Round the result
            return Math.Round(result, 2);
        }
        catch (Exception ex)
        {
            Console.WriteLine(ex.Message);
            return price;
        }
    }
}

public static class Program
{
    public static void Main()
    {
        var calc = new DiscountCalculatorFactory().Create();
        decimal[] prices = { 0m, 0.01m, 9.99m, 19.95m, 100m, 1234.565m, 99999.99m };
        decimal[] pcts = { 0m, 5m, 12.5m, 15m, 33.333m, 50m, 100m };
        int n = 0, diff = 0;
        foreach (var p in prices)
            foreach (var q in pcts)
            {
                n++;
                if (calc.Apply(p, q) != Money.ApplyPercent(p, q)) diff++;
            }
        Console.WriteLine($"ordinary inputs: {n} cases, {diff} differ");

        Console.Write("agent, overflow input -> ");
        var r = calc.Apply(decimal.MaxValue, -50m);
        Console.WriteLine($"returned {(r == decimal.MaxValue ? "the undiscounted price" : r.ToString())}");
        try { Money.ApplyPercent(decimal.MaxValue, -50m); Console.WriteLine("helper returned"); }
        catch (OverflowException) { Console.WriteLine("helper, overflow input -> OverflowException (caller sees the error)"); }
    }
}
