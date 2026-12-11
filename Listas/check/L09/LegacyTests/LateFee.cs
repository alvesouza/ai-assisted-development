// L09 Q8: the legacy class (statement) and the same class after Extract Interface + Parameterize Constructor.
public sealed record Invoice(int Id, DateTime Due, decimal Amount);

public static class Db   // legacy static helper: in production it opens the real database
{
    public static Invoice LoadInvoice(int id) =>
        throw new InvalidOperationException("no production database in a test run");
}

public class LateFeeServiceLegacy
{
    public decimal FeeFor(int invoiceId)
    {
        var inv = Db.LoadInvoice(invoiceId);
        var days = (DateTime.Now.Date - inv.Due.Date).Days;
        if (days <= 0) return 0m;
        return Math.Min(days * 0.5m, inv.Amount * 0.1m);
    }
}

// ---- after the dependency-breaking steps ----
public interface IInvoiceSource { Invoice Load(int id); }

public sealed class DbInvoiceSource : IInvoiceSource           // instance delegator over the static
{
    public Invoice Load(int id) => Db.LoadInvoice(id);
}

public class LateFeeService
{
    private readonly IInvoiceSource invoices;
    private readonly TimeProvider clock;

    public LateFeeService() : this(new DbInvoiceSource(), TimeProvider.System) { }   // old callers unchanged
    public LateFeeService(IInvoiceSource invoices, TimeProvider clock)
    {
        this.invoices = invoices;
        this.clock = clock;
    }

    public decimal FeeFor(int invoiceId)
    {
        var inv = invoices.Load(invoiceId);
        var days = (clock.GetLocalNow().Date - inv.Due.Date).Days;   // local date, as DateTime.Now was
        if (days <= 0) return 0m;
        return Math.Min(days * 0.5m, inv.Amount * 0.1m);
    }
}
