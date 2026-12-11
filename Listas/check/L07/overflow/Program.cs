// L07 Question 4 (Pragmatic Programmer Ex 19, item 6): "(a + 1) <= a" can be true.
// C# int arithmetic is unchecked by default: int.MaxValue + 1 wraps to int.MinValue.
int a = int.MaxValue;
int b = unchecked(a + 1);
Console.WriteLine($"a = {a}, a + 1 = {b}, (a + 1) <= a: {b <= a}");
try
{
    int c = checked(a + 1);
    Console.WriteLine($"checked: {c}");
}
catch (OverflowException e)
{
    Console.WriteLine($"checked(a + 1) throws {e.GetType().Name}");
}
// Item 1: a month with fewer than 28 days. .NET uses the proleptic Gregorian calendar,
// so it cannot show September 1752 (19 days in the British calendar); it reports 30.
Console.WriteLine($"DateTime.DaysInMonth(1752, 9) = {DateTime.DaysInMonth(1752, 9)}");
