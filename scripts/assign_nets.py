import re

PCB_FILE = "Pro_V2/Pro_V2.kicad_pcb"
OUTPUT_FILE = "Pro_V2/Pro_V2.kicad_pcb"

with open(PCB_FILE, "r") as f:
    content = f.read()

# Net numbers from current PCB check:
# Net 1: GND
# Net 98: +3V3
# Unique HE_OUT nets will start from a high number to avoid collisions (e.g., 200+)

def update_footprint_nets(match):
    footprint_block = match.group(0)
    ref_match = re.search(r'\(fp_text reference "(SW\d+)"', footprint_block)
    if not ref_match:
        return footprint_block
    
    sw_num = int(ref_match.group(1).replace("SW", ""))
    
    # Pad 1 -> +3V3 (Net 98)
    # Pad 2 -> Unique Analog (Net 200 + sw_num)
    # Pad 3 -> GND (Net 1)
    
    # First, clear existing pads in the block to rebuild them cleanly
    # (Note: This is a simplified regex approach for demonstration)
    
    new_pad1 = f'  (pad 1 smd rect (at -0.95 1.05) (size 0.8 1.1) (layers B.Cu B.Paste B.Mask) (net 98 "+3V3"))'
    new_pad2 = f'  (pad 2 smd rect (at 0.95 1.05) (size 0.8 1.1) (layers B.Cu B.Paste B.Mask) (net {200+sw_num} "HE_OUT{sw_num}"))'
    new_pad3 = f'  (pad 3 smd rect (at 0 -1.05) (size 0.8 1.1) (layers B.Cu B.Paste B.Mask) (net 1 "GND"))'
    
    # Replace the existing pad definitions
    footprint_block = re.sub(r'\(pad 1 smd rect.*?\)', new_pad1, footprint_block)
    footprint_block = re.sub(r'\(pad 2 smd rect.*?\)', new_pad2, footprint_block)
    
    # If pad 3 doesn't exist (it won't in the raw footprint swap), insert it before the closing bracket
    if '(pad 3' not in footprint_block:
        footprint_block = footprint_block.rstrip().rstrip(')') + "\n" + new_pad3 + "\n  )"
    else:
        footprint_block = re.sub(r'\(pad 3 smd rect.*?\)', new_pad3, footprint_block)
        
    return footprint_block

# Match HE footprint blocks
pattern = r'\(footprint "HE_footprints:DRV5053_MX".*?\(fp_text reference "SW\d+".*?\)'
content = re.sub(pattern, update_footprint_nets, content, flags=re.DOTALL)

with open(OUTPUT_FILE, "w") as f:
    f.write(content)

print("PCB Net assignment completed.")
