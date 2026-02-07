from renderer import ModelRenderer

r = ModelRenderer()

tests = [
    "red",
    ["red"],
    [1.0, 0.2, 0.2],
    ["1.0", "0.2", "0.2"],
    {"color":"green"},
    [0.1, 0.9, 0.5, 0.7],
    "unknowncolor",
]

for t in tests:
    rgba = r._normalize_color(t, alpha=0.8)
    print(f"input={t!r} -> rgba={rgba}")
