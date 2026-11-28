import re

def parse_vtt(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # regex for VTT timestamp: 00:01:23.456 --> 00:01:27.890
    blocks = content.split('\n\n')
    lines_parsed = []
    
    for b in blocks:
        lines = b.strip().split('\n')
        timestamp_line = None
        text_lines = []
        for l in lines:
            if '-->' in l:
                timestamp_line = l
            elif timestamp_line:
                # clean VTT tags like <c> </c> or <00:00:00>
                cleaned = re.sub(r'<[^>]+>', '', l).strip()
                if cleaned:
                    text_lines.append(cleaned)
        if timestamp_line and text_lines:
            match = re.search(r'(\d+:\d+:\d+\.\d+|\d+:\d+\.\d+)\s+-->\s+(\d+:\d+:\d+\.\d+|\d+:\d+\.\d+)', timestamp_line)
            if match:
                start, end = match.group(1), match.group(2)
                text = " ".join(text_lines)
                lines_parsed.append((start, end, text))
    return lines_parsed

entries = parse_vtt('shukracharya_subs.hi-orig.vtt')

# deduplicate consecutive identical texts
deduped = []
for start, end, text in entries:
    if not deduped or deduped[-1][2] != text:
        deduped.append((start, end, text))

# Print out in 1-minute blocks or key dramatic dialogue sections
print(f"Total subtitle entries: {len(deduped)}")
with open('parsed_subtitles.txt', 'w', encoding='utf-8') as f_out:
    for s, e, t in deduped:
        f_out.write(f"[{s} --> {e}] {t}\n")

print("Saved to parsed_subtitles.txt")
