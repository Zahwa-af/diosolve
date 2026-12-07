"""Ikon garis (SVG, 24×24) yang dipakai di seluruh tampilan DioSolve.

Semua ikon digambar dengan gaya yang sama: garis 1.8, ujung membulat, warna mengikuti teks.
"""

from markupsafe import Markup

_DOT = 'fill="currentColor" stroke="none"'

ICON_PATHS = {
    "home": '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V20a1 1 0 0 0 1 1h4v-6h4v6h4a1 1 0 0 0 1-1V9.5"/>',
    # Titik-titik kisi bilangan bulat yang dilalui sebuah garis: solusi bulat ax + by = c.
    "lattice": (
        '<path d="M4 20 20 4"/>'
        f'<circle cx="6" cy="18" r="2" {_DOT}/><circle cx="12" cy="12" r="2" {_DOT}/>'
        f'<circle cx="18" cy="6" r="2" {_DOT}/>'
        f'<circle cx="6" cy="6" r="1" {_DOT}/><circle cx="12" cy="6" r="1" {_DOT}/>'
        f'<circle cx="6" cy="12" r="1" {_DOT}/><circle cx="18" cy="12" r="1" {_DOT}/>'
        f'<circle cx="12" cy="18" r="1" {_DOT}/><circle cx="18" cy="18" r="1" {_DOT}/>'
    ),
    # Siklus modulo dengan tanda kongruen di tengah.
    "cycle": (
        '<path d="M20 12a8 8 0 1 1-2.34-5.66"/><path d="M20 4v4h-4"/>'
        '<path d="M9 9.5h6M9 12h6M9 14.5h6"/>'
    ),
    "book": (
        '<path d="M12 6.5C10.5 5 8 4.5 4 4.5v14c4 0 6.5.5 8 2 1.5-1.5 4-2 8-2v-14c-4 0-6.5.5-8 2z"/>'
        '<path d="M12 6.5v14"/>'
    ),
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5"/><path d="M12 7.6h.01"/>',
    "arrow-right": '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    "arrow-up": '<path d="M12 19V5"/><path d="m6 11 6-6 6 6"/>',
    "arrow-down": '<path d="M12 5v14"/><path d="m6 13 6 6 6-6"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "check-circle": '<circle cx="12" cy="12" r="9"/><path d="m8 12.5 2.8 2.8L16.5 9.5"/>',
    "x-circle": '<circle cx="12" cy="12" r="9"/><path d="m9 9 6 6M15 9l-6 6"/>',
    "alert": '<path d="M12 3.5 2.5 20h19L12 3.5z"/><path d="M12 10v4.5"/><path d="M12 17.4h.01"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "trash": '<path d="M4 7h16"/><path d="M9 7V4.5h6V7"/><path d="M6.5 7l1 12.5h9l1-12.5"/>',
    "printer": '<path d="M7 9V3.5h10V9"/><rect x="3.5" y="9" width="17" height="8" rx="2"/><path d="M7 14h10v6.5H7z"/>',
    "copy": (
        '<rect x="8.5" y="8.5" width="12" height="12" rx="2"/>'
        '<path d="M15.5 8.5v-3a2 2 0 0 0-2-2h-8a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h3"/>'
    ),
    "bulb": (
        '<path d="M9 18h6M10 21h4"/>'
        '<path d="M12 3a6 6 0 0 0-3.6 10.8c.6.5 1.1 1.3 1.1 2.2h5c0-.9.5-1.7 1.1-2.2A6 6 0 0 0 12 3z"/>'
    ),
    "sigma": '<path d="M17.5 5h-11l6 7-6 7h11"/>',
    "swap": '<path d="M4 8h14l-3.5-3.5"/><path d="M20 16H6l3.5 3.5"/>',
    "calc": (
        '<rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M8.5 7h7"/>'
        '<path d="M8.5 11.5h.01M12 11.5h.01M15.5 11.5h.01M8.5 15h.01M12 15h.01M15.5 15h.01'
        'M8.5 18h.01M12 18h.01M15.5 18h.01"/>'
    ),
    "flag": '<path d="M5 21V4"/><path d="M5 4h11l-2 4 2 4H5"/>',
    "help": (
        '<circle cx="12" cy="12" r="9"/><path d="M9.6 9.4a2.5 2.5 0 1 1 3.4 2.4c-.6.3-1 .9-1 1.6v.4"/>'
        '<path d="M12 17h.01"/>'
    ),
    "chevron-down": '<path d="m6 9 6 6 6-6"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11"/><path d="M4.5 6h.01M4.5 12h.01M4.5 18h.01"/>',
    "reset": (
        '<path d="M4 12a8 8 0 0 1 13.7-5.7L20 8.5"/><path d="M20 4v4.5h-4.5"/>'
        '<path d="M20 12a8 8 0 0 1-13.7 5.7L4 15.5"/><path d="M4 20v-4.5h4.5"/>'
    ),
    # Pembagian (Algoritma Euclid), penggabungan dua besaran (Identitas Bezout).
    "divide": f'<path d="M5 12h14"/><circle cx="12" cy="6.5" r="1.4" {_DOT}/><circle cx="12" cy="17.5" r="1.4" {_DOT}/>',
    "merge": '<path d="M6 4v5a6 6 0 0 0 6 6 6 6 0 0 0 6-6V4"/><path d="M12 15v5"/>',
    "shield": '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8 7.5 9.5 4.3-1.5 7.5-4.9 7.5-9.5V6L12 3z"/><path d="m9 12 2.2 2.2L15.5 10"/>',
    "code": '<path d="m8 8-4 4 4 4M16 8l4 4-4 4"/><path d="m13.5 5-3 14"/>',
    "devices": (
        '<rect x="2.5" y="5" width="13" height="10" rx="1.5"/><path d="M6 19h6"/>'
        '<rect x="17" y="8" width="4.5" height="11" rx="1.2"/>'
    ),
}

ICONS = {name: Markup(paths) for name, paths in ICON_PATHS.items()}
