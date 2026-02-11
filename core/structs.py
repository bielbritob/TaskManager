import ctypes
from ctypes import wintypes

# DataProcessStruct
class ProcessEntry32(ctypes.Structure):
    _fields_ = [
        ("dwSize", ctypes.c_uint32),
        ("cntUsage", ctypes.c_uint32),
        ("th32ProcessID", ctypes.c_uint32),
        ("th32DefaultHeapID", ctypes.c_void_p),
        ("th32ModuleID", ctypes.c_uint32),
        ("cntThreads", ctypes.c_uint32),
        ("th32ParentProcessID", ctypes.c_uint32),
        ("pcPriClassBase", ctypes.c_int32),
        ("dwFlags", ctypes.c_uint32),
        ("szExeFile", ctypes.c_char * 260),
    ]

# Cache Icon Struct
class BITMAP(ctypes.Structure):
    _fields_ = [
        ('bmType', wintypes.LONG),        # Tipo do bitmap
        ('bmWidth', wintypes.LONG),       # Largura em pixels
        ('bmHeight', wintypes.LONG),      # Altura em pixels
        ('bmWidthBytes', wintypes.LONG),  # Bytes por linha
        ('bmPlanes', wintypes.WORD),      # Número de planos de cor
        ('bmBitsPixel', wintypes.WORD),   # Bits por pixel (32 = RGBA)
        ('bmBits', wintypes.LPVOID)       # Ponteiro para os dados
    ]


# One Icon Struct
class ICONINFO(ctypes.Structure):
    _fields_ = [
        ('fIcon', wintypes.BOOL),      # True se for ícone, False se for cursor
        ('xHotspot', wintypes.DWORD),  # Posição X do hotspot (para cursores)
        ('yHotspot', wintypes.DWORD),  # Posição Y do hotspot
        ('hbmMask', wintypes.HBITMAP), # Handle do bitmap de máscara
        ('hbmColor', wintypes.HBITMAP) # Handle do bitmap colorido
    ]