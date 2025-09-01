def split_slash_ignore_brackets(s):
    parts = []
    current = []
    bracket_level = 0

    for char in s:
        if char == '[':
            bracket_level += 1
            current.append(char)
        elif char == ']':
            bracket_level -= 1
            current.append(char)
        elif char == '/' and bracket_level == 0:
            parts.append(''.join(current))
            current = []
        else:
            current.append(char)

    if current:
        parts.append(''.join(current))

    return parts
