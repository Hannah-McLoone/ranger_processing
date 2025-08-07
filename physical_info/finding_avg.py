import rasterio

files = ['elevation.tif', 'population.tif', 'forest_condition.tif']

starts = []
ends = []

for f in files:
    with rasterio.open(f) as src:
        b = src.bounds
        starts.append((b.left, b.bottom))
        ends.append((b.right, b.top))

avg_start = (
    sum(x for x, _ in starts) / len(starts),
    sum(y for _, y in starts) / len(starts)
)

avg_end = (
    sum(x for x, _ in ends) / len(ends),
    sum(y for _, y in ends) / len(ends)
)

print("Average start:", avg_start)
print("Average end:", avg_end)
