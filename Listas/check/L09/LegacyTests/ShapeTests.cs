public class ShapeTests
{
    [Theory]
    [InlineData(0.0)] [InlineData(1.0)] [InlineData(2.5)] [InlineData(10.0)]
    public void Subclasses_give_the_legacy_areas(double s)
    {
        Assert.Equal(new ShapeLegacy(ShapeLegacy.SQUARE, s).Area(), new Square(s).Area());
        Assert.Equal(new ShapeLegacy(ShapeLegacy.CIRCLE, s).Area(), new Circle(s).Area());
        Assert.Equal(new ShapeLegacy(ShapeLegacy.RIGHT_TRIANGLE, s).Area(), new RightTriangle(s).Area());
    }

    [Fact]
    public void Window_delegates_to_its_region()
    {
        var a = new Window(new Rect(0, 0, 4, 3));
        var b = new Window(new Rect(3, 2, 5, 5));
        var c = new Window(new Rect(4, 0, 2, 2));
        Assert.Equal(12, a.Area);
        Assert.True(a.Overlaps(b));
        Assert.False(a.Overlaps(c));   // touching edges do not overlap
    }
}
