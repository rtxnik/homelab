"""Keep the board datum from the mechanical drawing on the 0.2 mm profile."""


def exceptions(c):
    text = ""
    seat = c["pcb_seat"]
    for z in (round(seat-c["bore_depth"],3),seat):
        text += f'''
[[accept]]
rule = "off_layer"
z = {z}
why = "Mini-ITX stack and pilot floor. Both round up 0.05 mm, preserving {c['bore_depth']} mm depth."
'''
    return text
