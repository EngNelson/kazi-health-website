"""One-off: subset and convert the fonts to WOFF for the site. Output is committed to build/src/fonts so CI needs no font tools.
Licences: Inter (SIL OFL 1.1), Poppins (SIL OFL 1.1), Lora (SIL OFL 1.1). Keep the licence texts with the files when distributing."""
import os
from fontTools import subset
from fontTools.ttLib import TTFont

B = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(B, "src", "fonts")
os.makedirs(OUT, exist_ok=True)
G = "/usr/share/fonts/truetype/google-fonts/"
I = "/usr/share/fonts/opentype/inter/"
JOBS = [(I + "Inter-Regular.otf", "inter-400"), (I + "Inter-Medium.otf", "inter-500"), (I + "Inter-SemiBold.otf", "inter-600"),
        (G + "Poppins-Medium.ttf", "poppins-500"), (G + "Poppins-Bold.ttf", "poppins-700"), (G + "Lora-Variable.ttf", "lora-var")]
UNI = list(range(0x20, 0x7F)) + list(range(0xA0, 0x100)) + [0x152, 0x153, 0x178, 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x20AC, 0x2192, 0x2122]
for src, name in JOBS:
    opts = subset.Options()
    opts.flavor = "woff"
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    f = TTFont(src)
    s = subset.Subsetter(opts)
    s.populate(unicodes=UNI)
    s.subset(f)
    f.flavor = "woff"
    p = os.path.join(OUT, name + ".woff")
    f.save(p)
    print(name, os.path.getsize(p) // 1024, "KB")
