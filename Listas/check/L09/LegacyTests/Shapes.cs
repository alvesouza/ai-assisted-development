// L09 Q5 and Q6: PP Exercises 39 and 40 in C#.
// Q5 before: one class with a type code and a switch.
public class ShapeLegacy(int shapeType, double size)
{
    public const int SQUARE = 1, CIRCLE = 2, RIGHT_TRIANGLE = 3;
    public double Area() => shapeType switch
    {
        SQUARE => size * size,
        CIRCLE => Math.PI * size * size / 4.0,
        RIGHT_TRIANGLE => size * size / 2.0,
        _ => 0,
    };
}

// Q5 after: Replace Type Code with Subclasses; a new shape is a new class, no switch to edit.
public abstract class Shape(double size)
{
    public double Size { get; } = size;
    public abstract double Area();
}
public sealed class Square(double size) : Shape(size) { public override double Area() => Size * Size; }
public sealed class Circle(double size) : Shape(size) { public override double Area() => Math.PI * Size * Size / 4.0; }
public sealed class RightTriangle(double size) : Shape(size) { public override double Area() => Size * Size / 2.0; }

// Q6 after: a window HAS a shape (delegation), so non-rectangular windows need no change to Window.
public interface IRegion
{
    int Area { get; }
    bool Overlaps(IRegion other);
}
public sealed record Rect(int X, int Y, int Width, int Height) : IRegion
{
    public int Area => Width * Height;
    public bool Overlaps(IRegion other) => other is Rect r
        ? X < r.X + r.Width && r.X < X + Width && Y < r.Y + r.Height && r.Y < Y + Height
        : throw new NotSupportedException("overlap between different region kinds");   // see the solution's note
}
public sealed class Window(IRegion region)
{
    public IRegion Region { get; set; } = region;
    public bool Overlaps(Window w) => Region.Overlaps(w.Region);
    public int Area => Region.Area;
}
