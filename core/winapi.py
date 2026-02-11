import ctypes
from ctypes import wintypes
from core.structs import ProcessEntry32
from core.pmanager import ProcessInfo
from core.structs import ICONINFO
from core.structs import BITMAP


# Loads the winDLL
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

# Specify type of params to the Windows Function(DLL)
kernel32.CreateToolhelp32Snapshot.argtypes = [
    wintypes.DWORD,  # dwFlags
    wintypes.DWORD   # th32ProcessID
]

# Specify type of Values to the Windows Function(DLL)
kernel32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE

kernel32.Process32First.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(ProcessEntry32)
]

kernel32.Process32First.restype = wintypes.BOOL

kernel32.Process32Next.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(ProcessEntry32)
]

kernel32.Process32Next.restype = wintypes.BOOL

TH32CS_SNAPPROCESS = 0x00000002
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value

kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
kernel32.CloseHandle.restype = wintypes.BOOL


# Define OpenProcess kernel32 things
kernel32.OpenProcess.restype = wintypes.HANDLE
kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)

# CloseHandle(hObject)
kernel32.CloseHandle.restype = wintypes.BOOL
kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)


# Define necessary constants and function prototypes max path sttrs
MAX_PATH = 260
# PROCESS_QUERY_LIMITED_INFORMATION (0x1000) is a lighter-weight access right than PROCESS_QUERY_INFORMATION (0x0400)
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000 # only access and read ,i guess

# Loads de psapi DLL

psapi = ctypes.WinDLL('psapi', use_last_error=True)




# GetModuleFileNameExW(hProcess, hModule, lpImageFileName, nSize)
# Use W for the wide-character (Unicode) version
psapi.GetModuleFileNameExW.restype = wintypes.DWORD
psapi.GetModuleFileNameExW.argtypes = (wintypes.HANDLE, wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD)


# Extract icon things
shell32 = ctypes.WinDLL('shell32', use_last_error=True)
user32 = ctypes.WinDLL('user32', use_last_error=True)
gdi32 = ctypes.WinDLL('gdi32', use_last_error=True)

# ExtractIconExW - Extrai ícones de um arquivo
# UINT ExtractIconExW(
#   LPCWSTR lpszFile,    // Caminho do arquivo
#   int nIconIndex,      // Índice do ícone (geralmente 0)
#   HICON *phiconLarge,  // Ponteiro para ícone grande
#   HICON *phiconSmall,  // Ponteiro para ícone pequeno
#   UINT nIcons          // Quantos ícones extrair
# );
shell32.ExtractIconExW.argtypes = [
    wintypes.LPCWSTR,                    # Nome do arquivo
    ctypes.c_int,                         # Índice do ícone
    ctypes.POINTER(wintypes.HICON),      # Array de ícones grandes
    ctypes.POINTER(wintypes.HICON),      # Array de ícones pequenos
    wintypes.UINT                         # Quantidade
]
shell32.ExtractIconExW.restype = wintypes.UINT


user32.GetIconInfo.argtypes = [wintypes.HICON, ctypes.POINTER(ICONINFO)]
user32.GetIconInfo.restype = wintypes.BOOL

# GetObject - Pega informações sobre um objeto GDI (bitmap, brush, etc)
gdi32.GetObjectW.argtypes = [wintypes.HGDIOBJ, ctypes.c_int, wintypes.LPVOID]
gdi32.GetObjectW.restype = ctypes.c_int

# GetBitmapBits - Copia os pixels do bitmap para um buffer
gdi32.GetBitmapBits.argtypes = [wintypes.HBITMAP, wintypes.LONG, wintypes.LPVOID]
gdi32.GetBitmapBits.restype = wintypes.LONG

# DeleteObject - Libera recursos GDI
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
gdi32.DeleteObject.restype = wintypes.BOOL

# DestroyIcon - Libera um ícone
user32.DestroyIcon.argtypes = [wintypes.HICON]
user32.DestroyIcon.restype = wintypes.BOOL

def list_processes(SupressLog: bool = False):
    if SupressLog:
        debugKey = False
    else:
        debugKey = True
    snapshot = kernel32.CreateToolhelp32Snapshot(
        TH32CS_SNAPPROCESS,
        0
    )

    if snapshot == INVALID_HANDLE_VALUE:
        raise RuntimeError("Falha ao criar snapshot")

    entry = ProcessEntry32()
    entry.dwSize = ctypes.sizeof(ProcessEntry32)

    processes = []

    success = kernel32.Process32First(snapshot, ctypes.byref(entry))


    #icon things
    def extract_icon_pixels(exe_path, icon_size=16):
        """
        Extrai ícone de um .exe e retorna array de pixels RGBA

        Args:
            exe_path: Caminho do executável
            icon_size: Tamanho desejado (16 para pequeno, 32 para grande)

        Returns:
            Lista de floats [r,g,b,a, r,g,b,a, ...] normalizada (0.0-1.0)
            ou None se falhar
        """

        # 1. Criar arrays para guardar os handles dos ícones
        large_icons = (wintypes.HICON * 1)()  # Array de 1 HICON
        small_icons = (wintypes.HICON * 1)()

        # 2. Extrair ícones do arquivo
        num_icons = shell32.ExtractIconExW(
            exe_path,  # Caminho do exe
            0,  # Índice 0 (primeiro ícone)
            large_icons,  # Onde guardar ícone grande
            small_icons,  # Onde guardar ícone pequeno
            1  # Extrair apenas 1 ícone
        )

        if num_icons == 0:
            if debugKey:
                print(f"Nenhum ícone encontrado em {exe_path}")
            return None

        # 3. Escolher qual ícone usar (pequeno ou grande)
        hicon = small_icons[0] if icon_size <= 16 else large_icons[0]

        if not hicon:
            if debugKey:
                print("Handle do ícone inválido")
            return None

        # 4. Pegar informações do ícone
        icon_info = ICONINFO()
        if not user32.GetIconInfo(hicon, ctypes.byref(icon_info)):
            user32.DestroyIcon(hicon)
            if debugKey:
                print(f"Falha ao pegar info do ícone. Erro: {ctypes.get_last_error()}")
            return None

        # 5. Pegar informações do bitmap colorido
        bmp = BITMAP()
        if not gdi32.GetObjectW(icon_info.hbmColor, ctypes.sizeof(BITMAP), ctypes.byref(bmp)):
            gdi32.DeleteObject(icon_info.hbmMask)
            gdi32.DeleteObject(icon_info.hbmColor)
            user32.DestroyIcon(hicon)
            if debugKey:
                print(f"Falha ao pegar objeto bitmap. Erro: {ctypes.get_last_error()}")
            return None

        width = bmp.bmWidth
        height = bmp.bmHeight
        bits_per_pixel = bmp.bmBitsPixel

        if debugKey:
            print(f"Ícone: {width}x{height}, {bits_per_pixel} bits/pixel")

        # 6. Alocar buffer para os pixels
        buffer_size = width * height * 4  # 4 bytes por pixel (BGRA)
        pixel_buffer = ctypes.create_string_buffer(buffer_size)

        # 7. Copiar pixels do bitmap para o buffer
        bytes_copied = gdi32.GetBitmapBits(
            icon_info.hbmColor,
            buffer_size,
            pixel_buffer
        )



        if bytes_copied == 0:
            if debugKey:
                print(f"Falha ao copiar bits. Erro: {ctypes.get_last_error()}")
            gdi32.DeleteObject(icon_info.hbmMask)
            gdi32.DeleteObject(icon_info.hbmColor)
            user32.DestroyIcon(hicon)
            return None


        # Make this be int
        pixel_bytes = bytes(pixel_buffer)
        # 8. Converter de BGRA para RGBA e normalizar (0-1)
        pixels = [] # (msm esquema da texture rgb do dearpygui)
        for i in range(0, buffer_size, 4):
            b = pixel_bytes[i] / 255.0
            g = pixel_bytes[i + 1] / 255.0
            r = pixel_bytes[i + 2] / 255.0
            a = pixel_bytes[i + 3] / 255.0

            pixels.extend([r, g, b, a])  # RGBA

        # 9. Limpar recursos
        gdi32.DeleteObject(icon_info.hbmMask)
        gdi32.DeleteObject(icon_info.hbmColor)
        user32.DestroyIcon(hicon)

        return pixels
    # path things
    def get_process_path(pid):
        """
        Retrieves the full path of a process given its PID using ctypes.
        """
        # Open the process with the required access rights
        hProcess = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)

        if not hProcess:
            if debugKey:
                print(f"Could not open process {pid}. Error code: {ctypes.get_last_error()}")
            return None

        # Buffer to store the image filename (path)
        image_file_name = ctypes.create_unicode_buffer(MAX_PATH)

        # Get the image file name
        # The first module (hModule=None) is the executable itself
        bytes_returned = psapi.GetModuleFileNameExW(hProcess, None, image_file_name, MAX_PATH)

        # Close the process handle
        kernel32.CloseHandle(hProcess)

        if bytes_returned > 0:
            return image_file_name.value
        else:
            if debugKey:
                print(f"Could not get process image filename for PID {pid}. Error code: {ctypes.get_last_error()}")
            return None

    while success:
        processes.append(
            ProcessInfo(
                pid=entry.th32ProcessID,
                name=entry.szExeFile.decode(errors="ignore"),
                parent_pid=entry.th32ParentProcessID,
                threads=entry.cntThreads,
                path=get_process_path(pid=entry.th32ProcessID),
                icon=extract_icon_pixels(exe_path=get_process_path(pid=entry.th32ProcessID))
            )
        )
        success = kernel32.Process32Next(snapshot, ctypes.byref(entry))

    kernel32.CloseHandle(snapshot)
    return processes