from libs import *

# Parse input

image_p1, image_p2 = split_or_duplicate(read("example"), sep="\n\n")

# Part 1


def layer_with_fewest(image, n, width, height):
    img = min(
        (i for i in batched(image, width * height)),
        key=lambda i: i.count(n),
    )
    return img.count("1") * img.count("2")


part_one(
    layer_with_fewest(
        image_p1, "0", 3 if read.from_example else 25, 2 if read.from_example else 6
    )
)

# Part 2


def render(image, width, height):
    g = Grid.of_size(width, height).fill("?")
    for img in batched(image, width * height):
        for p in g:
            if g[p] == "?":
                v = img[p.x + width * p.y]
                g[p] = " #?"[int(v)]
    return g


part_two(
    render(image_p2, 2 if read.from_example else 25, 2 if read.from_example else 6)
)
