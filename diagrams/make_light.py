"""Make light-background versions of the WhalePi diagrams by swapping the dark palette."""
import re, sys, pathlib

LIGHT = {
    "#121218": "#FFFFFF", "#1E1E26": "#F4F6F9", "#17171E": "#F6FBF7", "#2A2A35": "#D5D9E0",
    "#6C6C7A": "#7A808C", "#B0B0B0": "#5A606B", "#E8E8E8": "#1E1E26",
    "#5DADE2": "#1F6FB2", "#3498DB": "#2E86C1", "#58D68D": "#1E8449", "#F4D03F": "#B7860B",
    "#E74C3C": "#C0392B", "#1F5E3A": "#D4EFDF",
    # sea gradient (drifter): light at the surface, slightly deeper blue below
    "#16324A": "#E4F1FB", "#11243A": "#D3E7F6", "#0B1220": "#BFD9EE",
}

def lighten(svg: str) -> str:
    return re.sub(r"#[0-9A-Fa-f]{6}\b", lambda m: LIGHT.get(m.group(0).upper(), m.group(0)), svg)

if __name__ == "__main__":
    src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    dst.write_text(lighten(src.read_text()))
