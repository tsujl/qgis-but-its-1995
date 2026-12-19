"""Original pixel art drawn on integer coordinates; no Microsoft assets."""
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "qgis_but_its_1995/assets/icons"


def rect(x, y, w, h, color):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>'


def path(d, color):
    return f'<path d="{d}" fill="{color}"/>'


def save(name, parts, width=16, height=16):
    (OUT / (name + ".svg")).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" shape-rendering="crispEdges">'
        + "".join(parts) + '</svg>\n', encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    black, gray, white, navy, yellow = '#000000', '#808080', '#ffffff', '#000080', '#ffff00'
    save('new', [path('M3 1H10L14 5V15H3Z', black), path('M4 2H9V6H13V14H4Z', white), path('M10 2V5H13Z', '#c0c0c0'), rect(6,8,5,1,gray), rect(6,10,5,1,gray)])
    save('open', [path('M1 4V14H14V5H7V3H2V4Z', black), path('M2 5H6V6H13V8H2Z', '#c0c000'), path('M1 8H15L12 14H0Z', black), path('M2 9H14L11 13H1Z', yellow)])
    save('save', [rect(1,1,14,14,black), rect(2,2,12,12,navy), rect(4,2,7,5,'#c0c0c0'), rect(8,2,2,4,black), rect(4,9,8,5,white), rect(5,10,6,1,gray), rect(5,12,6,1,gray)])
    for sign in ('in','out'):
        parts = [path('M4 1H9V2H11V4H12V9H10V11H9V12H4V11H2V9H1V4H2V2H4Z',black), rect(4,2,5,9,'#00ffff'), rect(2,4,9,5,'#00ffff'), rect(9,10,2,2,gray), rect(11,11,2,2,black), rect(12,12,2,3,black), rect(4,6,5,1,navy)]
        if sign == 'in': parts.append(rect(6,4,1,5,navy))
        save('zoom-' + sign,parts)
    save('extent', [rect(1,1,14,14,black),rect(2,2,12,12,white),path('M3 7V3H7V4H5L7 6L6 7L4 5V7Z',navy),path('M9 3H13V7H12V5L10 7L9 6L11 4H9Z',navy),path('M3 9H4V11L6 9L7 10L5 12H7V13H3Z',navy),path('M12 9H13V13H9V12H11L9 10L10 9L12 11Z',navy)])
    save('pan', [path('M4 2H6V0H8V1H10V2H12V7H14V10H13V12H12V15H5V13H3V10H1V7H3V8H4Z',black),path('M5 3H6V8H7V1H8V8H9V2H10V8H11V3H12V10H11V12H10V14H6V12H4V9H3V8H2V7H3V9H5Z','#ffffc0')])
    save('identify', [rect(2,1,12,14,navy),rect(3,2,10,12,'#00ffff'),rect(7,3,2,2,navy),rect(6,7,3,1,navy),rect(7,8,2,4,navy),rect(6,12,4,1,navy)])
    save('table', [rect(1,2,14,12,black),rect(2,3,12,2,navy),rect(2,6,12,7,white),rect(5,6,1,7,gray),rect(10,6,1,7,gray),rect(2,8,12,1,gray),rect(2,11,12,1,gray)])
    save('edit', [path('M1 11L11 1L15 5L5 15H1Z',black),path('M3 11L11 3L13 5L5 13Z',yellow),path('M2 12V14H4Z','#ffffc0'),path('M11 2L12 1L15 4L14 5Z','#ff8080')])
    save('measure', [rect(1,4,14,8,black),rect(2,5,12,6,yellow),*[rect(x,5,1,4 if x%4==2 else 2,black) for x in range(2,14,2)]])
    save('select', [path('M2 1V14L5 11L7 15L10 14L8 10H13Z',black),path('M3 3V11L5 9L8 13L9 13L6 9H10Z',white)])
    undo = [path('M1 6L6 1V4H10V5H13V7H15V12H13V9H11V8H6V11Z',black),path('M3 6L5 4V5H10V6H12V8H14V10H13V8H11V7H5V9Z',yellow)]
    save('undo',undo)
    save('redo',['<g transform="translate(16 0) scale(-1 1)">',*undo,'</g>'])
    save('layers', [path('M0 11L8 7L16 11L8 15Z',black),path('M1 10L8 6L15 10L8 14Z','#00ffff'),path('M0 7L8 3L16 7L8 11Z',black),path('M1 6L8 2L15 6L8 10Z','#00c000'),path('M0 4L8 0L16 4L8 8Z',black),path('M2 4L8 1L14 4L8 7Z',yellow)])
    save('settings', [rect(1,1,14,14,black),rect(2,2,12,12,'#c0c0c0'),rect(4,3,1,10,gray),rect(8,3,1,10,gray),rect(12,3,1,10,gray),rect(3,5,3,3,black),rect(7,9,3,3,black),rect(11,4,3,3,black),rect(3,5,2,2,white),rect(7,9,2,2,white),rect(11,4,2,2,white)])
    save('terminal',[rect(0,1,16,14,black),rect(1,2,14,2,navy),rect(1,5,14,9,black),path('M3 7L6 9L3 11V10L5 9L3 8Z',white),rect(7,11,4,1,white)])
    save('check',[path('M1 5H3V7H5V5H7V3H9V1H11V4H9V6H7V8H5V10H3V8H1Z',black)],12,12)
    for name, color in (('check-white', white), ('check-disabled', '#606060')):
        save(name,[path('M1 5H3V7H5V5H7V3H9V1H11V4H9V6H7V8H5V10H3V8H1Z',color)],12,12)
    save('dash',[rect(2,5,8,3,gray)],12,12)
    # Complete indicator artwork keeps all four frame edges visible even on
    # white item views. Do not depend on native checkbox drawing underneath QSS.
    for disabled in (False, True):
        face, edge, inner, mark = (('#c0c0c0', '#999999', '#808080', '#606060')
                                   if disabled else (white, '#808080', '#404040', black))
        frame = [rect(0,0,16,16,edge), rect(1,1,14,14,face),
                 rect(1,1,14,1,inner), rect(1,1,1,14,inner)]
        for state in ('unchecked','checked','mixed'):
            parts = list(frame)
            if state == 'checked':
                parts.append(path('M3 7H5V9H6V7H8V5H10V3H12V6H10V8H8V10H6V12H5V10H3Z',mark))
            elif state == 'mixed':
                parts.append(rect(4,6,7,3,mark))
            save('checkbox-' + state + ('-disabled' if disabled else ''), parts,16,16)
    save('up',[path('M3 0H4V1H5V2H6V3H7V4H0V3H1V2H2V1H3Z',black)],7,4)
    save('down',[path('M0 0H7V1H6V2H5V3H4V4H3V3H2V2H1V1H0Z',black)],7,4)
    save('left',[path('M0 3V4H1V5H2V6H3V7H4V0H3V1H2V2H1V3Z',black)],4,7)
    save('right',[path('M0 0H1V1H2V2H3V3H4V4H3V5H2V6H1V7H0Z',black)],4,7)
    save('close',[path('M1 1H3V2H4V3H5V2H6V1H8V3H7V4H6V5H7V6H8V8H6V7H5V6H4V7H3V8H1V6H2V5H3V4H2V3H1Z',black)],9,9)
    save('restore',[rect(2,0,7,7,black),rect(3,2,5,4,white),rect(0,3,7,7,black),rect(1,5,5,4,white)],10,10)
    radio = [path('M4 0H10V1H12V3H13V4H14V10H13V12H11V13H10V14H4V13H2V11H1V10H0V4H1V2H3V1H4Z',gray),path('M4 2H10V3H11V4H12V10H11V11H10V12H4V11H3V10H2V4H3V3H4Z',white)]
    save('radio',radio,14,14)
    save('radio-checked',radio+[rect(5,4,4,6,black),rect(4,5,6,4,black)],14,14)
    radio_disabled = [part.replace(white, '#c0c0c0') for part in radio]
    save('radio-disabled', radio_disabled,14,14)
    save('radio-checked-disabled',radio_disabled+[rect(5,4,4,6,'#606060'),rect(4,5,6,4,'#606060')],14,14)
    save('grip',[rect(2,y,2,2,gray) for y in (2,6,10)]+[rect(4,y,2,2,white) for y in (3,7,11)],8,16)
    # A raised Windows 95-style button, readable without a font dependency.
    digits = (("11111", "10001", "10001", "11111", "00001", "00001", "11111"),
              ("11111", "10000", "10000", "11111", "00001", "00001", "11111"))
    parts = [rect(0, 0, 32, 32, black),
             rect(0, 0, 31, 31, white),
             rect(1, 1, 30, 30, gray),
             rect(1, 1, 29, 29, '#dfdfdf'),
             rect(2, 2, 28, 28, '#c0c0c0')]
    for index, rows in enumerate(digits):
        for y, row in enumerate(rows):
            for x, pixel in enumerate(row):
                if pixel == "1":
                    parts.append(rect(5 + index * 12 + x * 2, 9 + y * 2, 2, 2, black))
    save('retro', parts, 32, 32)



if __name__ == '__main__':
    main()
