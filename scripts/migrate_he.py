import re
import uuid

SCH_FILE = "Pro_V2/Pro_V2.kicad_sch"
OUTPUT_FILE = "Pro_V2/Pro_V2.kicad_sch"

def generate_uuid():
    return str(uuid.uuid4())

with open(SCH_FILE, "r") as f:
    content = f.read()

# 1. Add DRV5053 to lib_symbols if not present
drv5053_symbol = """
	(symbol "HE_footprints:DRV5053"
		(in_bom yes)
		(on_board yes)
		(property "Reference" "SW"
			(at 0 5.08 0)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Value" "DRV5053"
			(at 0 2.54 0)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(symbol "DRV5053_0_1"
			(pin power_in line
				(at -5.08 2.54 0)
				(length 2.54)
				(name "VCC"
					(effects
						(font
							(size 1.27 1.27)
						)
					)
				)
				(number "1"
					(effects
						(font
							(size 1.27 1.27)
						)
					)
				)
			)
			(pin output line
				(at 5.08 0 180)
				(length 2.54)
				(name "OUT"
					(effects
						(font
							(size 1.27 1.27)
						)
					)
				)
				(number "2"
					(effects
						(font
							(size 1.27 1.27)
						)
					)
				)
			)
			(pin power_in line
				(at -5.08 -2.54 0)
				(length 2.54)
				(name "GND"
					(effects
						(font
							(size 1.27 1.27)
						)
					)
				)
				(number "3"
					(effects
						(font
							(size 1.27 1.27)
						)
					)
				)
			)
		)
	)"""

if 'symbol "HE_footprints:DRV5053"' not in content:
    content = content.replace("(lib_symbols", "(lib_symbols" + drv5053_symbol)

# 2. Add 74HC4067 to lib_symbols if not present
mux_symbol = """
	(symbol "HE_footprints:74HC4067"
		(in_bom yes)
		(on_board yes)
		(property "Reference" "U"
			(at 0 22.86 0)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(property "Value" "74HC4067"
			(at 0 20.32 0)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)
		(symbol "74HC4067_0_1"
			(pin power_in line (at -10.16 17.78 0) (length 2.54) (name "VCC") (number "24"))
			(pin power_in line (at -10.16 -17.78 0) (length 2.54) (name "GND") (number "12"))
			(pin bidirectional line (at 10.16 0 180) (length 2.54) (name "COM") (number "1"))
			(pin input line (at -10.16 12.7 0) (length 2.54) (name "S0") (number "10"))
			(pin input line (at -10.16 10.16 0) (length 2.54) (name "S1") (number "11"))
			(pin input line (at -10.16 7.62 0) (length 2.54) (name "S2") (number "14"))
			(pin input line (at -10.16 5.08 0) (length 2.54) (name "S3") (number "13"))
			(pin input line (at -10.16 0 0) (length 2.54) (name "EN") (number "15"))
		)
	)"""
if 'symbol "HE_footprints:74HC4067"' not in content:
    content = content.replace("(lib_symbols", "(lib_symbols" + mux_symbol)

# 3. Replace all SW1-SW58 symbol instances
def replace_switch(match):
    full_block = match.group(0)
    ref_match = re.search(r'\(property "Reference" "(SW\d+)"', full_block)
    if not ref_match:
        return full_block
    
    ref = ref_match.group(1)
    
    # Change lib_id
    full_block = re.sub(r'\(lib_id "Switch:SW_Push"\)', '(lib_id "HE_footprints:DRV5053")', full_block)
    # Change Value
    full_block = re.sub(r'\(property "Value" ".*?"', '(property "Value" "DRV5053"', full_block)
    # Change Footprint
    full_block = re.sub(r'\(property "Footprint" ".*?"', '(property "Footprint" "HE_footprints:DRV5053_MX"', full_block)
    
    # Add pin 3 if missing
    if '(pin "3"' not in full_block:
        pin3_uuid = generate_uuid()
        full_block = full_block.replace(')\n\t\t(instances', f')\n\t\t(pin "3"\n\t\t\t(uuid "{pin3_uuid}")\n\t\t)\n\t\t(instances')
    
    return full_block

content = re.sub(r'\(symbol\s+\(lib_id "Switch:SW_Push"\).*?\(instances.*?\)\s+\)', replace_switch, content, flags=re.DOTALL)

# 4. Remove Diodes D1-D58
content = re.sub(r'\(symbol\s+\(lib_id "Device:D"\).*?\(property "Reference" "D\d+".*?\(instances.*?\)\s+\)', '', content, flags=re.DOTALL)

with open(OUTPUT_FILE, "w") as f:
    f.write(content)

print("Electrical migration completed successfully.")
