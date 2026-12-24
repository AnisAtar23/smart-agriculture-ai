import re

num_pattern = re.compile(
    r'(?P<ai>[\d\.]+(?:\s*[\-\–]\s*[\d\.]+)?(?:\s*(?:%|g|gm|kg))?)\s+'
    r'(?P<form>[\d\.]+(?:\s*[\-\–]\s*[\d\.]+)?(?:\s*(?:%|g|gm|kg|ml|l|ltr))?)\s+'
    r'(?P<dilution>[\d\.]+(?:\s*[\-\–]\s*[\d\.]+)?(?:\s*(?:L|liter|ltr|litre))?)\s+'
    r'(?P<phi>\d+)(?:\s*days)?\s*$',
    re.IGNORECASE
)

test_lines = [
    'Tomato Red spider mites and Leaf Miner 8.6 – 11.4 450 - 600 500 3',
    'Cotton Aphids, Jassids 10 50 500 – 600 15',
    'Chilli Thrips 10 – 20 50 – 100 500 – 600 03',
    'Rice (Paddy) Brown plant hopper 10 – 20 50 – 100 500 – 600 07',
    'Potato Late blight (Phytophthora infestans) 100 500 375-500 19',
    'Chilli Fruitrot, Powdery mildew 125gm 500 ml 500-750 5',
    'Tomato Early & Late blight 125gm 500ml 500 3'
]

for tl in test_lines:
    m = num_pattern.search(tl)
    if m:
        text_before = tl[:m.start()].strip()
        print(f"MATCH: crop_pest='{text_before}' | ai='{m.group('ai')}' | form='{m.group('form')}' | dil='{m.group('dilution')}' | phi='{m.group('phi')}'")
    else:
        print("NO MATCH:", tl)
